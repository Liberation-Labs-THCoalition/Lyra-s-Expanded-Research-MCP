"""Semantic Scholar MCP server — Phase 1: 8 core tools."""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mcp.server import FastMCP

import config
import s2_client
from models import S2Paper, S2Author

mcp = FastMCP("semantic-scholar")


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
            "fields": config.PAPER_FIELDS,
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
            params={"fields": config.PAPER_FIELDS},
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
                "fields": config.AUTHOR_FIELDS,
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
            params={"fields": config.AUTHOR_FIELDS},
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


if __name__ == "__main__":
    mcp.run(transport="stdio")
