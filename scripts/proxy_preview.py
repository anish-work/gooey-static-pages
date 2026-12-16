#!/usr/bin/env python3
"""Serve a folder the way gooey.ai serves this site, to check pages before they ship.

    python3 scripts/proxy_preview.py dist                # the built site (npm run build)
    python3 scripts/proxy_preview.py path/to/checkout    # a branch with no build step, such as master
    python3 scripts/proxy_preview.py dist --user Ada     # as a logged-in user called Ada

Then open http://127.0.0.1:8787/<route>, as you would open gooey.ai/<route>. It runs two servers:

  * the CDN (port 8788), imitating Cloudflare Pages (gooey-static-pages.pages.dev): it serves the folder, redirects
    /route to /route/ and /x.html to /x (308), and allows any origin, as pages.dev does;
  * the proxy (port 8787), imitating serve_static_file in GooeyAI's routers/static_pages.py
    (docs/astro-migration.md, section 3), for a path that no Gooey route matched:
      1. pages-sitemap.xml is fetched from the CDN and returned; 503 if the fetch fails, the body is empty, or its
         content type has no "xml";
      2. any other path with a file extension gets a 308 to the CDN;
      3. any other path is fetched from the CDN, following redirects; a non-2xx answer becomes a 404. The first
         <!-- GOOEY-BASE-HREF --> becomes <base href="<final CDN URL>" /> followed by a stand-in for the Google tag
         that records each gtag() call in window.__gtagCalls, and with --user the first >Login< becomes >Hi, <name><.
         The query string is dropped, as the real proxy does.

Port 0 picks a free port; the first line printed gives the URLs. Standard library only.
"""

from __future__ import annotations

import argparse
import http.client
import mimetypes
import pathlib
import posixpath
import sys
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PLACEHOLDER = "<!-- GOOEY-BASE-HREF -->"
# The real tag (GooeyAI templates/gtag.html) defines gtag() over window.dataLayer and loads Google's script; this one
# keeps the calls instead, so a check can see that a page's own scripts reached gtag().
GTAG = ("<script>window.dataLayer = window.dataLayer || []; window.__gtagCalls = [];"
        " function gtag() { dataLayer.push(arguments); window.__gtagCalls.push(Array.from(arguments)); }"
        " gtag('js', new Date()); gtag('config', 'G-PROXY-PREVIEW');</script>")
TYPES = {".geojson": "application/geo+json", ".ttf": "font/ttf", ".woff2": "font/woff2", ".webp": "image/webp",
         ".js": "text/javascript", ".mjs": "text/javascript", ".xml": "application/xml"}


def content_type(path: pathlib.Path) -> str:
    kind = TYPES.get(path.suffix.lower()) or mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    return kind + "; charset=utf-8" if kind.startswith("text/") else kind


class Cdn(BaseHTTPRequestHandler):
    root: pathlib.Path

    def do_GET(self) -> None:  # noqa: N802 - http.server's naming
        url = urllib.parse.urlsplit(self.path)
        path = urllib.parse.unquote(url.path)
        query = f"?{url.query}" if url.query else ""
        if path.endswith("/index.html"):
            return self.redirect(path[: -len("index.html")] + query)
        if path.endswith(".html"):
            return self.redirect(path[: -len(".html")] + query)
        file = (self.root / path.lstrip("/")).resolve()
        if file != self.root and self.root not in file.parents:
            return self.send_error(404)
        if path.endswith("/"):
            return self.send_file(file / "index.html")
        if file.is_file():
            return self.send_file(file)
        if file.with_name(file.name + ".html").is_file():
            return self.send_file(file.with_name(file.name + ".html"))
        if (file / "index.html").is_file():
            return self.redirect(path + "/" + query)
        self.send_error(404)

    def redirect(self, location: str) -> None:
        self.send_response(308)
        self.send_header("Location", location)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def send_file(self, file: pathlib.Path) -> None:
        if not file.is_file():
            return self.send_error(404)
        body = file.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type(file))
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "public, max-age=0, must-revalidate")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args) -> None:
        pass


def fetch(url: str, headers: dict[str, str] | None = None) -> tuple[int, str, bytes, str]:
    """GET url, following redirects as `requests` does: (status, content type, body, final URL)."""
    for _ in range(10):
        parts = urllib.parse.urlsplit(url)
        conn = http.client.HTTPConnection(parts.netloc, timeout=10)
        conn.request("GET", parts.path + (f"?{parts.query}" if parts.query else ""), headers=headers or {})
        resp = conn.getresponse()
        body = resp.read()
        conn.close()
        if resp.status in (301, 302, 303, 307, 308) and resp.getheader("Location"):
            url = urllib.parse.urljoin(url, resp.getheader("Location"))
            continue
        return resp.status, resp.getheader("Content-Type", ""), body, url
    raise OSError(f"too many redirects from {url}")


class Proxy(BaseHTTPRequestHandler):
    cdn: str
    user: str | None

    def do_GET(self) -> None:  # noqa: N802 - http.server's naming
        relpath = urllib.parse.unquote(urllib.parse.urlsplit(self.path).path).strip("/") or "index"
        cdn_url = posixpath.join(self.cdn, relpath)

        if relpath == "pages-sitemap.xml":
            try:
                status, kind, body, _ = fetch(cdn_url)
            except OSError:
                return self.send_error(503)
            if not 200 <= status < 400 or not body or "xml" not in kind:
                return self.send_error(503)
            return self.respond(200, "application/xml", body)

        if posixpath.splitext(relpath)[1]:
            self.send_response(308)
            self.send_header("Location", cdn_url)
            self.send_header("Content-Length", "0")
            return self.end_headers()

        status, _, body, final_url = fetch(cdn_url, {"Cache-Control": "no-cache"})
        if not 200 <= status < 400:
            return self.send_error(404)
        html = body.decode("utf-8").replace(PLACEHOLDER, f'<base href="{final_url}" />{GTAG}', 1)
        if self.user:
            html = html.replace(">Login<", f">Hi, {self.user}<", 1)
        self.respond(status, "text/html; charset=utf-8", html.encode("utf-8"))

    def respond(self, status: int, kind: str, body: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args) -> None:
        pass


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", type=pathlib.Path, help="the site to serve: dist/, or a checkout of a branch without a build")
    ap.add_argument("--port", type=int, default=8787, help="the proxy's port, gooey.ai's stand-in (default 8787)")
    ap.add_argument("--cdn-port", type=int, default=8788, help="the CDN's port, pages.dev's stand-in (default 8788)")
    ap.add_argument("--user", help="serve pages as if this user were logged in")
    args = ap.parse_args()
    if not args.folder.is_dir():
        sys.exit(f"{args.folder} is not a folder (for dist/, run npm run build first)")

    cdn = ThreadingHTTPServer(("127.0.0.1", args.cdn_port), type("Cdn", (Cdn,), {"root": args.folder.resolve()}))
    cdn_url = f"http://127.0.0.1:{cdn.server_address[1]}"
    proxy = ThreadingHTTPServer(("127.0.0.1", args.port), type("Proxy", (Proxy,), {"cdn": cdn_url, "user": args.user}))
    threading.Thread(target=cdn.serve_forever, daemon=True).start()
    print(f"proxy http://127.0.0.1:{proxy.server_address[1]} cdn {cdn_url} folder {args.folder}", flush=True)
    try:
        proxy.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
