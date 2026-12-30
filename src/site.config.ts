import type {
  FooterConfig,
  LinkConfig,
  ProfileConfig,
  PublicationConfig,
  SiteConfig,
} from "@/types"

export const SITE: SiteConfig = {
  title: "Helen Roche",
  description: "Historian and Classicist",
  href: "https://helenroche.com",
  author: "Helen Roche",
  dir: "ltr",
  defaultPageImage: "/img/social-preview.png",
  defaultPostImage: "/img/social-preview.png",

  locale: {
    lang: "en-GB",
    options: {
      day: "numeric",
      month: "short",
      year: "numeric",
      timeZone: "UTC",
    },
  },

  // Table of contents depth shared by blog posts and project detail pages.
  tocMaxDepth: 3,

  blog: {
    featuredPostCount: 3,
    postsPerPage: 8,
    shareActions: ["x"],
  },

  home: {
    careerHighlightCount: 0,
    updateCount: 0,
    publicationCount: 3,
  },

  favicon: "/favicon.ico",
  prerender: true,
  npmCDN: "https://cdn.jsdelivr.net/npm",

  // license: {
  //   label: "CC-BY-4.0",
  //   href: "https://creativecommons.org/licenses/by/4.0/",
  // },
}

export const PROFILE: ProfileConfig = {
  name: SITE.title,
  tagline: "Professor of Modern European Cultural History",
  /* email: "hi@mychiffonn.com", */
  // location: "Durham University",
  // pronouns: "they/them",
  links: {
    /*  github: "https://github.com/mychiffonn",*/
    website: "https://archivetales.com/",
  },
  highlightLinks: ["github"],
  linksPlacement: {
    /*  header: ["email", "github", "website"],*/
    header: ["website"],
    about: false,
    footer: false,
  },
}

export const NAV_LINKS: LinkConfig[] = [
  { href: "/publications", label: "Publications" },
  { href: "/talks", label: "Talks" },
  { href: "/research", label: "Research" },
  { href: "/outreach", label: "Outreach" },
  { href: "/news", label: "News" },
  // { href: "/blog", label: "Blog" },
]

export const NAVIGATION: LinkConfig[] = NAV_LINKS.map(({ href, label }) => ({
  href,
  label,
}))

export const PUB_CONFIG: PublicationConfig = {
  maxFirstAuthors: 6,
  maxLastAuthors: 1,
  highlightAuthor: {
    firstName: "Helen",
    lastName: "Roche",
    aliases: ["H. Roche"],
  },
  equalSymbols: {
    first: "*",
    second: "†",
    third: "‡",
    last: "§",
  },
}

export const FOOTER: FooterConfig = {
  credits: false,
  // sourceCode: "https://github.com/mychiffonn/myscholar",
  // sourceContent:
  //   "https://github.com/mychiffonn/myscholar/tree/main/src/content",
  footerLinks: [],
}

if (import.meta.env.DEV && typeof window === "undefined") {
  const {
    FooterConfigSchema,
    ProfileConfigSchema,
    PublicationConfigSchema,
    SiteConfigSchema,
  } = await import("@/schemas")
  SiteConfigSchema.parse(SITE)
  ProfileConfigSchema.parse(PROFILE)
  FooterConfigSchema.parse(FOOTER)
  PublicationConfigSchema.parse(PUB_CONFIG)
}
