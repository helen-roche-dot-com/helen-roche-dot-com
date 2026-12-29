/**
 * Publication loading and processing utilities
 */
import { PUB_CONFIG } from "@site-config"

import {
  expandHierarchicalKeywords,
  getPublicationData,
  getSelectedPublications,
  parseBibTeX,
  parsePublicationKeywords,
  sortPublications,
  sortPublicationsByRelevance,
} from "./utils"

import { getCollection } from "astro:content"

/**
 * Load all publications from the Astro content collection.
 */
export async function loadAllPublications() {
  const entries = await getCollection("publications")

  const sorted = entries.sort((a, b) => b.data.year - a.data.year)

  const publicationsByYear: Record<string, typeof entries> = {}

  for (const publication of sorted) {
    const year = publication.data.year.toString()

    if (!publicationsByYear[year]) {
      publicationsByYear[year] = []
    }

    publicationsByYear[year].push(publication)
  }

  const years = Object.keys(publicationsByYear)
    .map(Number)
    .sort((a, b) => b - a)

  return {
    publicationsByYear,
    years,
    allPublicationsFlat: sorted,
    allKeywords: [],
  }
}

/**
 * Load selected publications from the Astro content collection.
 */
export async function loadSelectedPublications() {
  const entries = await getCollection("publications")

  return entries
    .filter((publication) => publication.data.selected)
    .sort((a, b) => b.data.year - a.data.year)
}
