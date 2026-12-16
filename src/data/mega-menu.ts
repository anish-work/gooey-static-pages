// The MegaMenu's content: the Figma file "MegaMenu" (748S0rwiJoJBnEDeZWtWq4), page "Mega menu", copied as drawn.
// Header.astro renders it twice: the desktop panels and the phone drawer. Where the phone frames shorten a line,
// `phoneDescription` holds it. Icons are the Figma exports in public/mega-menu/, unedited; the photos are in
// src/assets/mega-menu/ and are resized at build time.
//
// Left out on purpose (see docs/design-tokens.md, "MegaMenu"): "Model pages" and "Model leaderboards" (planned pages
// with no live URL yet), and the account menu's workspace row (the gooey.ai proxy only sends the user's name).
import type { ImageMetadata } from "astro";
import featurePlatform from "../assets/mega-menu/feature-platform.jpg";
import featureResearch from "../assets/mega-menu/feature-research.jpg";
import featureCareers from "../assets/mega-menu/feature-careers.jpg";
import sectorAgriculture from "../assets/mega-menu/sector-agriculture.jpg";
import sectorHealth from "../assets/mega-menu/sector-health.jpg";
import sectorEducation from "../assets/mega-menu/sector-education.jpg";
import sectorCulture from "../assets/mega-menu/sector-culture.jpg";
import sectorGovernment from "../assets/mega-menu/sector-government.jpg";

/** A file in public/mega-menu/, without its .svg. */
export type IconName =
  | "icon-robot"
  | "icon-explore"
  | "icon-bulk"
  | "icon-globe"
  | "icon-speech"
  | "icon-docs"
  | "icon-api"
  | "icon-github"
  | "icon-sovereignty"
  | "icon-ecocost"
  | "icon-lokalibrary"
  | "icon-people"
  | "icon-chart"
  | "icon-newspaper"
  | "icon-videos"
  | "icon-faq"
  | "icon-help"
  | "icon-careers"
  | "icon-contact";

export interface MenuLink {
  title: string;
  description: string;
  /** The phone drawer's shorter line, where Figma has one. */
  phoneDescription?: string;
  /** Absent for the Company panel's offices, which are addresses, not links. */
  href?: string;
  /** Icon tile (Mega/Link kind=icon); absent for a plain link. */
  icon?: IconName;
  /** Another domain: shows the arrow-up-right after the title. */
  external?: boolean;
  /** Shows the "New" tag after the title. */
  isNew?: boolean;
}

export interface Column {
  eyebrow: string;
  links: MenuLink[];
  /** Desktop only: the phone drawer leaves this column out. */
  desktopOnly?: boolean;
}

export interface SectorCard {
  title: string;
  description: string;
  phoneDescription: string;
  href: string;
  image: ImageMetadata;
}

export interface Feature {
  eyebrow: string;
  title: string;
  description: string;
  cta: string;
  href: string;
  image?: ImageMetadata;
}

export interface CtaLink {
  label: string;
  href: string;
}

export interface Panel {
  id: string;
  label: string;
  /** Solutions' picture cards, shown before its columns. */
  sectors?: { eyebrow: string; cards: SectorCard[] };
  columns: Column[];
  /** The last column on desktop; the phone drawer leaves feature cards out. */
  feature?: Feature;
  /** The strip under the panel on desktop. */
  footer: { text: string } & CtaLink;
  /** The link at the end of the group in the phone drawer, where Figma draws one. */
  phoneMore?: CtaLink;
}

export interface AccountLink {
  label: string;
  href: string;
  /** public/mega-menu/acct-<icon>.svg (16px, desktop menu) and sheet-<icon>.svg (20px, phone sheet). */
  icon: "members" | "api" | "billing" | "docs" | "blog" | "contact" | "logout";
}

const GOOEY = "https://gooey.ai";
const DOCS = "https://docs.gooey.ai/";
const BLOG = "https://blog.gooey.ai/";
const CONTACT = `${GOOEY}/contact`;
const LANGUAGE_EVALUATION = `${GOOEY}/language-evaluation/`;

export const HOME = `${GOOEY}/`;
export const PRICING = `${GOOEY}/pricing`;
export const LOGIN = `${GOOEY}/login/`;
export const BOOK_DEMO = `${CONTACT}#book-demo`;

export const PANELS: Panel[] = [
  {
    id: "platform",
    label: "Platform",
    columns: [
      {
        eyebrow: "BUILD",
        links: [
          {
            title: "Agent Builder",
            description:
              "Vibe-code an agent and ship it to WhatsApp, voice or web",
            href: `${GOOEY}/agent/`,
            icon: "icon-robot",
          },
          {
            title: "Explore workflows",
            description: "Fork and run ready-made AI recipes from your field",
            phoneDescription: "Fork and run ready-made AI recipes",
            href: `${GOOEY}/explore/`,
            icon: "icon-explore",
          },
          {
            title: "Bulk & evaluation",
            description: "Test any workflow or model on your own data",
            href: `${GOOEY}/bulk/`,
            icon: "icon-bulk",
          },
        ],
      },
      {
        eyebrow: "MODELS & LANGUAGES",
        links: [
          {
            title: "Language evaluations",
            description: "Which AI works best in 37 low-resource languages",
            phoneDescription: "Which AI works best in 37 languages",
            href: LANGUAGE_EVALUATION,
            icon: "icon-globe",
          },
          {
            title: "Speech & voice",
            description: "Speech recognition, translation and text-to-speech",
            phoneDescription: "Recognition, translation, text-to-speech",
            href: `${GOOEY}/speech/`,
            icon: "icon-speech",
          },
        ],
      },
      {
        eyebrow: "DEVELOPERS",
        links: [
          {
            title: "Docs",
            description: "Guides, recipes and API reference",
            phoneDescription: "Guides and API reference",
            href: DOCS,
            icon: "icon-docs",
            external: true,
          },
          {
            title: "API",
            description: "Endpoints and live examples",
            href: `${GOOEY}/api/`,
            icon: "icon-api",
          },
          {
            title: "GitHub",
            description: "Our open-source code",
            href: "https://github.com/GooeyAI",
            icon: "icon-github",
            external: true,
          },
        ],
      },
    ],
    feature: {
      eyebrow: "START HERE",
      title: "Build an AI agent in minutes",
      description:
        "Pick a model, add your documents and deploy to WhatsApp, voice or the web.",
      cta: "Open Agent Builder",
      href: `${GOOEY}/agent/`,
      image: featurePlatform,
    },
    footer: {
      text: "Plans and credits for teams of any size.",
      label: "See pricing",
      href: PRICING,
    },
  },
  {
    id: "solutions",
    label: "Solutions",
    sectors: {
      eyebrow: "BY SECTOR",
      cards: [
        {
          title: "Agriculture",
          description: "Multilingual advisory for farmers",
          phoneDescription: "Advisory for farmers",
          href: `${GOOEY}/agriculture`,
          image: sectorAgriculture,
        },
        {
          title: "Health",
          description: "Trusted guidance for health workers",
          phoneDescription: "Guidance for health workers",
          href: `${GOOEY}/health`,
          image: sectorHealth,
        },
        {
          title: "Education",
          description: "Learning support in any language",
          phoneDescription: "Learning in any language",
          href: `${GOOEY}/education`,
          image: sectorEducation,
        },
        {
          title: "Culture",
          description: "Creative AI for artists and institutions",
          phoneDescription: "Creative AI for artists",
          href: `${GOOEY}/culture`,
          image: sectorCulture,
        },
        {
          title: "Government",
          description: "Citizen-first AI for public service",
          phoneDescription: "AI for public service",
          href: `${GOOEY}/government`,
          image: sectorGovernment,
        },
      ],
    },
    columns: [
      {
        eyebrow: "CUSTOMER STORIES",
        links: [
          {
            title: "Farmer.CHAT",
            description: "Digital Green's farmer advisory",
            href: `${GOOEY}/farmer-chat`,
          },
          {
            title: "Ulangizi AI",
            description: "Advice for farmers in Malawi",
            href: `${GOOEY}/farmer-ai`,
          },
          {
            title: "UN IOM",
            description: "Health chatbot for migrants",
            href: `${GOOEY}/un-iom`,
          },
          {
            title: "Teach For India",
            description: "Support for teachers and students",
            href: `${GOOEY}/teachforindia`,
          },
          {
            title: "Gates Foundation",
            description: "Partnership",
            href: `${GOOEY}/gates-foundation`,
          },
          {
            title: "City of Seattle",
            description: "SEAmore voice AI for residents",
            href: `${GOOEY}/city-of-seattle`,
          },
        ],
      },
    ],
    footer: {
      text: "How we deliver impact in practice.",
      label: "See our impact",
      href: `${GOOEY}/impact`,
    },
    phoneMore: { label: "See our impact", href: `${GOOEY}/impact` },
  },
  {
    id: "research",
    label: "Research",
    columns: [
      {
        eyebrow: "FRAMEWORKS & REPORTS",
        links: [
          {
            title: "AI sovereignty",
            description: "How middle powers cooperate on AI",
            href: `${GOOEY}/sovereignty/`,
            icon: "icon-sovereignty",
          },
          {
            title: "EcoCost",
            description: "Carbon, water and energy labels for AI",
            href: `${GOOEY}/ecocost/`,
            icon: "icon-ecocost",
          },
          {
            title: "LokaLibrary",
            description: "Where communities shape intelligence",
            href: `${GOOEY}/lokalibrary/`,
            icon: "icon-lokalibrary",
          },
          {
            title: "BeyondBias",
            description: "Making AI more inclusive",
            href: `${GOOEY}/beyondbias`,
            icon: "icon-people",
          },
        ],
      },
      {
        eyebrow: "EVALUATIONS",
        links: [
          {
            title: "Language evaluations",
            description: "Scores for 37 low-resource languages",
            href: LANGUAGE_EVALUATION,
            icon: "icon-globe",
          },
          // Figma's planned /languages/<lang> hub doesn't exist yet; it points at the evaluations page meanwhile.
          {
            title: "Language pages",
            description: "One hub per language, with picks",
            phoneDescription: "One hub per language",
            href: LANGUAGE_EVALUATION,
            icon: "icon-chart",
            isNew: true,
          },
        ],
      },
      {
        eyebrow: "LATEST PAPERS",
        links: [
          {
            title: "Shaping AI: Ethics, Power and Responsibility",
            description: "Paper",
            href: `${GOOEY}/research/papers/shaping-ai-ethics-power-and-responsibility/`,
          },
          {
            title:
              "Beyond Bias: Evaluating Cultural AI Through Participation and Interpretation",
            description: "Paper",
            href: `${GOOEY}/research/papers/beyond-bias-evaluating-cultural-ai-through-participation-and-interpretation/`,
          },
          {
            title:
              "Beyond Bias: Participatory and Reflective Approaches to Cultural AI",
            description: "Paper",
            href: `${GOOEY}/research/papers/beyond-bias-participatory-and-reflective-approaches-to-cultural-ai/`,
          },
        ],
      },
    ],
    feature: {
      eyebrow: "RESEARCH HUB",
      title: "What we learn, we publish",
      description:
        "Papers, articles and the people behind them, all in one place.",
      cta: "Visit research",
      href: `${GOOEY}/research/`,
      image: featureResearch,
    },
    footer: {
      text: "Working on a low-resource language?",
      label: "Talk to the research team",
      href: CONTACT,
    },
    phoneMore: { label: "Visit research", href: `${GOOEY}/research/` },
  },
  {
    id: "resources",
    label: "Resources",
    columns: [
      {
        eyebrow: "LEARN",
        links: [
          {
            title: "Docs",
            description: "Guides, recipes and API reference",
            href: DOCS,
            icon: "icon-docs",
            external: true,
          },
          {
            title: "Blog",
            description: "Product updates and stories",
            href: BLOG,
            icon: "icon-newspaper",
            external: true,
          },
          {
            title: "Videos",
            description: "Walkthroughs on YouTube",
            href: "https://www.youtube.com/@gooeyai",
            icon: "icon-videos",
            external: true,
          },
        ],
      },
      {
        eyebrow: "HELP",
        links: [
          {
            title: "FAQ",
            description: "Answers to common questions",
            href: `${GOOEY}/faq`,
            icon: "icon-faq",
          },
          {
            title: "Help center",
            description: "Support articles",
            href: "https://help.gooey.ai/",
            icon: "icon-help",
            external: true,
          },
          {
            title: "Community",
            description: "Chat with other builders on Discord",
            phoneDescription: "Chat with builders on Discord",
            href: "https://discord.com/invite/7C84UyzVDg",
            icon: "icon-people",
            external: true,
          },
        ],
      },
    ],
    feature: {
      eyebrow: "FROM THE BLOG",
      title: "Gooey-powered Afiya AI wins the AI for Social Impact grand prize",
      description: "Read how the team built it.",
      cta: "Read the post",
      href: `${BLOG}gooey-powered-afiya-ai-wins-ai-for-social-impact-initiative-grand-prize-2026`,
    },
    footer: { text: "Need a hand?", label: "Book a demo", href: BOOK_DEMO },
  },
  {
    id: "company",
    label: "Company",
    columns: [
      {
        eyebrow: "ABOUT",
        links: [
          {
            title: "About us",
            description: "The team and our story",
            href: `${GOOEY}/team`,
            icon: "icon-people",
          },
          {
            title: "Careers",
            description: "Open roles",
            href: `${GOOEY}/jobs`,
            icon: "icon-careers",
          },
          {
            title: "Contact",
            description: "Sales, demos and partnerships",
            href: CONTACT,
            icon: "icon-contact",
          },
          {
            title: "Press",
            description: "press@gooey.ai",
            href: "mailto:press@gooey.ai",
            icon: "icon-newspaper",
          },
        ],
      },
      {
        eyebrow: "OFFICES",
        desktopOnly: true,
        links: [
          {
            title: "Seattle",
            description: "13034 39th Ave NE, Seattle, WA 98125",
          },
          {
            title: "Bangalore",
            description: "32/3, 6th Main Rd, Malleshwaram, Bangalore 560003",
          },
          {
            title: "London",
            description: "71-75 Shelton Street, Covent Garden, London WC2H 9JQ",
          },
        ],
      },
    ],
    feature: {
      eyebrow: "CAREERS",
      title: "Join the team",
      description: "See the open roles at Gooey.AI.",
      cta: "See open roles",
      href: `${GOOEY}/jobs`,
      image: featureCareers,
    },
    footer: {
      text: "Press enquiries go to press@gooey.ai.",
      label: "Email press",
      href: "mailto:press@gooey.ai",
    },
  },
];

/** The account menu (desktop) and account sheet (phone), in Figma's order; a rule goes before Log out. */
export const ACCOUNT_LINKS: AccountLink[] = [
  { label: "Members", href: `${GOOEY}/workspaces/members/`, icon: "members" },
  { label: "API", href: `${GOOEY}/account/api-keys/`, icon: "api" },
  { label: "Billing", href: `${GOOEY}/account/billing`, icon: "billing" },
  { label: "Docs", href: DOCS, icon: "docs" },
  { label: "Blog", href: BLOG, icon: "blog" },
  { label: "Contact", href: CONTACT, icon: "contact" },
];
export const LOGOUT: AccountLink = {
  label: "Log out",
  href: `${GOOEY}/logout/`,
  icon: "logout",
};
