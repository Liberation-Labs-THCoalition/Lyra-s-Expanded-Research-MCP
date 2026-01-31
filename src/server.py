"""Unified research MCP server — Semantic Scholar + OpenAlex + PubMed (17 tools)."""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mcp.server import FastMCP

import config
import s2_client
import openalex_client
import pubmed_client
from models import S2Paper, S2Author

mcp = FastMCP("research")


# ── Semantic Scholar Tools ──────────────────────────────────────────────────


@mcp.tool()
async def s2_search_papers(
    query: str,
    limit: int = 10,
    offset: int = 0,
    year: str = "",
    fields_of_study: str = "",
    open_access_only: bool = False,
) -> str:
    """Search Semantic Scholar for papers.

    Args:
        query: Search query string
        limit: Max results (default 10, max 100)
        offset: Pagination offset
        year: Year filter (e.g. "2023", "2020-2023", "2023-")
        fields_of_study: Comma-separated fields (e.g. "Computer Science,Philosophy")
        open_access_only: Only return open access papers

    Returns:
        JSON with paper metadata list
    """
    try:
        params = {
            "query": query,
            "limit": min(limit, 100),
            "offset": offset,
            "fields": config.S2_PAPER_FIELDS,
        }
        if year:
            params["year"] = year
        if fields_of_study:
            params["fieldsOfStudy"] = fields_of_study
        if open_access_only:
            params["openAccessPdf"] = ""

        data = await s2_client.graph_get("paper/search", params)
        papers = [S2Paper.from_api(p) for p in data.get("data", [])]
        return json.dumps({
            "success": True,
            "total": data.get("total", len(papers)),
            "offset": data.get("offset", offset),
            "count": len(papers),
            "papers": [p.to_dict() for p in papers],
        })
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
async def s2_get_paper(paper_id: str) -> str:
    """Get detailed metadata for a single paper.

    Args:
        paper_id: S2 paper ID, DOI, ArXiv ID (prefix with "ArXiv:"), CorpusId, etc.
            Examples: "649def34f8be52c8b66281af98ae884c09aef38b", "ArXiv:2303.07103", "DOI:10.18653/v1/2020.acl-main.447"

    Returns:
        JSON with full paper metadata
    """
    try:
        data = await s2_client.graph_get(
            f"paper/{paper_id}",
            params={"fields": config.S2_PAPER_FIELDS},
        )
        paper = S2Paper.from_api(data)
        return json.dumps({"success": True, "paper": paper.to_dict()})
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
async def s2_get_paper_citations(
    paper_id: str, limit: int = 50, offset: int = 0
) -> str:
    """Get papers that cite a given paper (forward citations).

    Args:
        paper_id: S2 paper ID or prefixed external ID (e.g. "ArXiv:2303.07103")
        limit: Max citations to return (default 50, max 1000)
        offset: Pagination offset

    Returns:
        JSON with citing papers
    """
    try:
        fields = "paperId,externalIds,url,title,abstract,venue,year,citationCount,authors,isOpenAccess"
        data = await s2_client.graph_get(
            f"paper/{paper_id}/citations",
            params={"fields": fields, "limit": min(limit, 1000), "offset": offset},
        )
        papers = []
        for item in data.get("data", []):
            citing = item.get("citingPaper", {})
            if citing.get("title"):
                papers.append(S2Paper.from_api(citing).to_dict())
        return json.dumps({
            "success": True,
            "count": len(papers),
            "offset": data.get("offset", offset),
            "papers": papers,
        })
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
async def s2_get_paper_references(
    paper_id: str, limit: int = 50, offset: int = 0
) -> str:
    """Get papers referenced by a given paper (backward citations).

    Args:
        paper_id: S2 paper ID or prefixed external ID (e.g. "ArXiv:2303.07103")
        limit: Max references to return (default 50, max 1000)
        offset: Pagination offset

    Returns:
        JSON with referenced papers
    """
    try:
        fields = "paperId,externalIds,url,title,abstract,venue,year,citationCount,authors,isOpenAccess"
        data = await s2_client.graph_get(
            f"paper/{paper_id}/references",
            params={"fields": fields, "limit": min(limit, 1000), "offset": offset},
        )
        papers = []
        for item in data.get("data", []):
            cited = item.get("citedPaper", {})
            if cited.get("title"):
                papers.append(S2Paper.from_api(cited).to_dict())
        return json.dumps({
            "success": True,
            "count": len(papers),
            "offset": data.get("offset", offset),
            "papers": papers,
        })
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
async def s2_search_authors(query: str, limit: int = 10, offset: int = 0) -> str:
    """Search for authors by name.

    Args:
        query: Author name search query
        limit: Max results (default 10, max 1000)
        offset: Pagination offset

    Returns:
        JSON with author metadata list
    """
    try:
        data = await s2_client.graph_get(
            "author/search",
            params={
                "query": query,
                "limit": min(limit, 1000),
                "offset": offset,
                "fields": config.S2_AUTHOR_FIELDS,
            },
        )
        authors = [S2Author.from_api(a) for a in data.get("data", [])]
        return json.dumps({
            "success": True,
            "total": data.get("total", len(authors)),
            "count": len(authors),
            "authors": [a.to_dict() for a in authors],
        })
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
async def s2_get_author(author_id: str) -> str:
    """Get detailed metadata for an author.

    Args:
        author_id: Semantic Scholar author ID

    Returns:
        JSON with author metadata
    """
    try:
        data = await s2_client.graph_get(
            f"author/{author_id}",
            params={"fields": config.S2_AUTHOR_FIELDS},
        )
        author = S2Author.from_api(data)
        return json.dumps({"success": True, "author": author.to_dict()})
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
async def s2_get_author_papers(
    author_id: str, limit: int = 50, offset: int = 0
) -> str:
    """Get papers by a specific author.

    Args:
        author_id: Semantic Scholar author ID
        limit: Max papers to return (default 50, max 1000)
        offset: Pagination offset

    Returns:
        JSON with paper list
    """
    try:
        fields = "paperId,externalIds,url,title,abstract,venue,year,citationCount,authors,isOpenAccess"
        data = await s2_client.graph_get(
            f"author/{author_id}/papers",
            params={"fields": fields, "limit": min(limit, 1000), "offset": offset},
        )
        papers = [S2Paper.from_api(p) for p in data.get("data", [])]
        return json.dumps({
            "success": True,
            "count": len(papers),
            "offset": data.get("offset", offset),
            "papers": [p.to_dict() for p in papers],
        })
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
async def s2_recommend_papers(
    paper_id: str = "",
    positive_paper_ids: str = "",
    negative_paper_ids: str = "",
    limit: int = 20,
    pool: str = "recent",
) -> str:
    """Get paper recommendations.

    Two modes:
    1. Single paper: provide paper_id for recommendations based on one paper
    2. Multi-paper: provide comma-separated positive_paper_ids (and optionally negative_paper_ids)

    Args:
        paper_id: Single paper ID for single-paper recommendations
        positive_paper_ids: Comma-separated paper IDs for positive examples
        negative_paper_ids: Comma-separated paper IDs for negative examples
        limit: Max recommendations (default 20, max 500)
        pool: "recent" or "all-cs" (single-paper mode only)

    Returns:
        JSON with recommended papers
    """
    try:
        fields = "paperId,externalIds,url,title,abstract,venue,year,citationCount,authors,isOpenAccess"
        params = {"fields": fields, "limit": min(limit, 500)}

        if paper_id:
            # Single paper mode — GET
            params["from"] = pool
            data = await s2_client.recommend_get(
                f"papers/forpaper/{paper_id}", params
            )
        elif positive_paper_ids:
            # Multi-paper mode — POST
            body = {
                "positivePaperIds": [
                    pid.strip() for pid in positive_paper_ids.split(",")
                ],
            }
            if negative_paper_ids:
                body["negativePaperIds"] = [
                    pid.strip() for pid in negative_paper_ids.split(",")
                ]
            data = await s2_client.recommend_post("papers/", body, params)
        else:
            return json.dumps({
                "success": False,
                "error": "Provide either paper_id or positive_paper_ids",
            })

        papers = [
            S2Paper.from_api(p).to_dict()
            for p in data.get("recommendedPapers", [])
            if p.get("title")
        ]
        return json.dumps({
            "success": True,
            "count": len(papers),
            "papers": papers,
        })
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})


# ── OpenAlex Tools ──────────────────────────────────────────────────────────


@mcp.tool()
async def openalex_search_works(
    query: str,
    per_page: int = 25,
    page: int = 1,
    year: str = "",
    concept: str = "",
    sort: str = "",
    open_access: bool = False,
) -> str:
    """Search OpenAlex for scholarly works (papers, articles, books, etc.).

    Args:
        query: Search query string
        per_page: Results per page (default 25, max 200)
        page: Page number (1-indexed)
        year: Year filter (e.g. "2023", "2020-2023")
        concept: Filter by concept/topic (e.g. "consciousness", "neural correlates")
        sort: Sort by: "cited_by_count", "publication_date", "relevance_score"
        open_access: Only return open access works

    Returns:
        JSON with works list, total count, pagination info
    """
    try:
        filters = {}
        if year:
            if "-" in year:
                parts = year.split("-")
                filters["from_publication_date"] = f"{parts[0]}-01-01"
                filters["to_publication_date"] = f"{parts[1]}-12-31"
            else:
                filters["publication_year"] = year
        if concept:
            filters["concepts.display_name.search"] = concept
        if open_access:
            filters["is_oa"] = "true"

        data = await openalex_client.search_works(query, filters or None, sort, per_page, page)
        works = [_format_openalex_work(w) for w in data.get("results", [])]
        return json.dumps({
            "success": True,
            "total": data.get("meta", {}).get("count", 0),
            "page": page,
            "count": len(works),
            "works": works,
        })
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
async def openalex_get_work(work_id: str) -> str:
    """Get detailed metadata for a single work.

    Args:
        work_id: OpenAlex ID (e.g. "W2741809807"), DOI (e.g. "https://doi.org/10.1038/s41586-024-07930-y"), or other identifier

    Returns:
        JSON with full work metadata
    """
    try:
        data = await openalex_client.get_work(work_id)
        return json.dumps({"success": True, "work": _format_openalex_work(data)})
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
async def openalex_search_authors(query: str, per_page: int = 25, page: int = 1) -> str:
    """Search OpenAlex for authors.

    Args:
        query: Author name query
        per_page: Results per page (default 25, max 200)
        page: Page number

    Returns:
        JSON with author list
    """
    try:
        data = await openalex_client.search_authors(query, per_page, page)
        authors = []
        for a in data.get("results", []):
            authors.append({
                "id": a.get("id", ""),
                "display_name": a.get("display_name", ""),
                "works_count": a.get("works_count", 0),
                "cited_by_count": a.get("cited_by_count", 0),
                "affiliations": [inst.get("display_name", "") for inst in (a.get("affiliations") or [])[:3]],
                "concepts": [c.get("display_name", "") for c in (a.get("x_concepts") or [])[:5]],
            })
        return json.dumps({
            "success": True,
            "total": data.get("meta", {}).get("count", 0),
            "count": len(authors),
            "authors": authors,
        })
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
async def openalex_get_citations(work_id: str, per_page: int = 25, page: int = 1) -> str:
    """Get works that cite a given work.

    Args:
        work_id: OpenAlex work ID or DOI
        per_page: Results per page (default 25, max 200)
        page: Page number

    Returns:
        JSON with citing works
    """
    try:
        data = await openalex_client.get_work_citations(work_id, per_page, page)
        works = [_format_openalex_work(w) for w in data.get("results", [])]
        return json.dumps({
            "success": True,
            "total": data.get("meta", {}).get("count", 0),
            "count": len(works),
            "works": works,
        })
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})


# ── PubMed Tools ────────────────────────────────────────────────────────────


@mcp.tool()
async def pubmed_search(
    query: str,
    max_results: int = 20,
    sort: str = "relevance",
) -> str:
    """Search PubMed for biomedical literature.

    Args:
        query: Search query. Supports PubMed syntax: [MeSH], [Author], [Journal], boolean AND/OR/NOT
        max_results: Maximum results (default 20, max 10000)
        sort: "relevance" or "pub_date"

    Returns:
        JSON with PMIDs and full article data (title, abstract, authors, MeSH terms)
    """
    try:
        search_data = await pubmed_client.search(query, max_results, sort)
        esearch = search_data.get("esearchresult", {})
        pmids = esearch.get("idlist", [])
        total = int(esearch.get("count", 0))

        articles = []
        if pmids:
            articles = await pubmed_client.fetch_abstracts(pmids)

        return json.dumps({
            "success": True,
            "total": total,
            "count": len(articles),
            "articles": articles,
        })
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
async def pubmed_get_paper(pmid: str) -> str:
    """Get full metadata for a PubMed article by PMID.

    Args:
        pmid: PubMed ID (e.g. "35213689")

    Returns:
        JSON with article metadata including abstract, authors, MeSH terms, DOI
    """
    try:
        articles = await pubmed_client.fetch_abstracts([pmid])
        if articles:
            return json.dumps({"success": True, "article": articles[0]})
        return json.dumps({"success": False, "error": f"PMID {pmid} not found"})
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
async def pubmed_find_related(pmid: str) -> str:
    """Find related articles for a PubMed article.

    Args:
        pmid: PubMed ID

    Returns:
        JSON with related PMIDs and scores
    """
    try:
        data = await pubmed_client.find_related(pmid)
        linksets = data.get("linksets", [])
        related = []
        if linksets:
            for linkset in linksets[0].get("linksetdbs", []):
                if linkset.get("linkname") == "pubmed_pubmed":
                    for link in linkset.get("links", [])[:50]:
                        related.append(link)
        return json.dumps({"success": True, "count": len(related), "related_pmids": related})
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
async def pubmed_get_citations(pmid: str) -> str:
    """Find articles that cite a given PubMed article.

    Args:
        pmid: PubMed ID

    Returns:
        JSON with citing PMIDs
    """
    try:
        data = await pubmed_client.find_citing(pmid)
        linksets = data.get("linksets", [])
        citing = []
        if linksets:
            for linkset in linksets[0].get("linksetdbs", []):
                if "citedin" in linkset.get("linkname", ""):
                    citing = linkset.get("links", [])
        return json.dumps({"success": True, "count": len(citing), "citing_pmids": citing})
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
async def pubmed_advanced_search(
    terms: str = "",
    author: str = "",
    mesh: str = "",
    journal: str = "",
    year_from: str = "",
    year_to: str = "",
    max_results: int = 20,
) -> str:
    """Advanced PubMed search with field-specific filters.

    Args:
        terms: General search terms
        author: Author name (e.g. "Chalmers DJ")
        mesh: MeSH term (e.g. "Consciousness")
        journal: Journal name
        year_from: Start year (e.g. "2020")
        year_to: End year (e.g. "2025")
        max_results: Maximum results (default 20)

    Returns:
        JSON with search results including full article data
    """
    try:
        parts = []
        if terms:
            parts.append(terms)
        if author:
            parts.append(f"{author}[Author]")
        if mesh:
            parts.append(f"{mesh}[MeSH]")
        if journal:
            parts.append(f"{journal}[Journal]")
        if year_from or year_to:
            yf = year_from or "1900"
            yt = year_to or "2099"
            parts.append(f"{yf}:{yt}[Date - Publication]")

        query = " AND ".join(parts) if parts else "science"

        search_data = await pubmed_client.search(query, max_results)
        esearch = search_data.get("esearchresult", {})
        pmids = esearch.get("idlist", [])
        total = int(esearch.get("count", 0))

        articles = []
        if pmids:
            articles = await pubmed_client.fetch_abstracts(pmids)

        return json.dumps({
            "success": True,
            "query_built": query,
            "total": total,
            "count": len(articles),
            "articles": articles,
        })
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})


# ── Helpers ─────────────────────────────────────────────────────────────────


def _format_openalex_work(w: dict) -> dict:
    """Extract key fields from an OpenAlex work object."""
    authorships = w.get("authorships") or []
    authors = []
    for a in authorships[:20]:
        author = a.get("author", {})
        authors.append({
            "name": author.get("display_name", ""),
            "id": author.get("id", ""),
            "institutions": [i.get("display_name", "") for i in (a.get("institutions") or [])[:2]],
        })

    concepts = [
        {"name": c.get("display_name", ""), "score": c.get("score", 0)}
        for c in (w.get("concepts") or [])[:8]
    ]

    return {
        "id": w.get("id", ""),
        "doi": w.get("doi", ""),
        "title": w.get("title", ""),
        "publication_date": w.get("publication_date", ""),
        "publication_year": w.get("publication_year"),
        "type": w.get("type", ""),
        "cited_by_count": w.get("cited_by_count", 0),
        "is_oa": w.get("open_access", {}).get("is_oa", False),
        "oa_url": w.get("open_access", {}).get("oa_url", ""),
        "source": (w.get("primary_location") or {}).get("source", {}).get("display_name", "") if w.get("primary_location") else "",
        "abstract": w.get("abstract_inverted_index") and _reconstruct_abstract(w["abstract_inverted_index"]) or "",
        "authors": authors,
        "concepts": concepts,
    }


def _reconstruct_abstract(inverted_index: dict) -> str:
    """Reconstruct abstract text from OpenAlex inverted index format."""
    if not inverted_index:
        return ""
    word_positions = []
    for word, positions in inverted_index.items():
        for pos in positions:
            word_positions.append((pos, word))
    word_positions.sort()
    return " ".join(word for _, word in word_positions)


if __name__ == "__main__":
    mcp.run(transport="stdio")
