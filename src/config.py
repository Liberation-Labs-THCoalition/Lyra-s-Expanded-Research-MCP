"""Configuration for unified research MCP server (Semantic Scholar + OpenAlex + PubMed)."""

import os

# ── Semantic Scholar ────────────────────────────────────────────────────────
S2_API_KEY = os.getenv("S2_API_KEY", "")
S2_GRAPH_BASE = "https://api.semanticscholar.org/graph/v1"
S2_RECOMMEND_BASE = "https://api.semanticscholar.org/recommendations/v1"
S2_DATASETS_BASE = "https://api.semanticscholar.org/datasets/v1"
S2_RATE_LIMIT_RPS = float(os.getenv("S2_RATE_LIMIT_RPS", "1"))

S2_PAPER_FIELDS = "paperId,corpusId,externalIds,url,title,abstract,venue,publicationVenue,year,referenceCount,citationCount,influentialCitationCount,isOpenAccess,openAccessPdf,fieldsOfStudy,s2FieldsOfStudy,publicationTypes,publicationDate,journal,authors"
S2_AUTHOR_FIELDS = "authorId,externalIds,url,name,affiliations,paperCount,citationCount,hIndex"

# ── OpenAlex ────────────────────────────────────────────────────────────────
OPENALEX_BASE = "https://api.openalex.org"
OPENALEX_API_KEY = os.getenv("OPENALEX_API_KEY", "")
OPENALEX_EMAIL = os.getenv("OPENALEX_EMAIL", "")
OPENALEX_RATE_LIMIT_RPS = float(os.getenv("OPENALEX_RATE_LIMIT_RPS", "10"))

# ── PubMed E-utilities ──────────────────────────────────────────────────────
PUBMED_BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
PUBMED_API_KEY = os.getenv("PUBMED_API_KEY", "")
PUBMED_RATE_LIMIT_RPS = float(os.getenv("PUBMED_RATE_LIMIT_RPS", "10"))

# ── Shared ──────────────────────────────────────────────────────────────────
REQUEST_TIMEOUT = float(os.getenv("RESEARCH_REQUEST_TIMEOUT", "30"))
