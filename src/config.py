"""Configuration for Semantic Scholar MCP server."""

import os
from pathlib import Path

# API Configuration
S2_API_KEY = os.getenv("S2_API_KEY", "")
S2_GRAPH_BASE = "https://api.semanticscholar.org/graph/v1"
S2_RECOMMEND_BASE = "https://api.semanticscholar.org/recommendations/v1"
S2_DATASETS_BASE = "https://api.semanticscholar.org/datasets/v1"

# Rate limiting: free tier = 1 req/s, authenticated = 10 req/s
RATE_LIMIT_RPS = float(os.getenv("S2_RATE_LIMIT_RPS", "1"))

# Default fields to request for papers
PAPER_FIELDS = "paperId,corpusId,externalIds,url,title,abstract,venue,publicationVenue,year,referenceCount,citationCount,influentialCitationCount,isOpenAccess,openAccessPdf,fieldsOfStudy,s2FieldsOfStudy,publicationTypes,publicationDate,journal,authors"

# Default fields for authors
AUTHOR_FIELDS = "authorId,externalIds,url,name,affiliations,paperCount,citationCount,hIndex"

# Timeout for HTTP requests (seconds)
REQUEST_TIMEOUT = float(os.getenv("S2_REQUEST_TIMEOUT", "30"))
