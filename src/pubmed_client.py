"""PubMed E-utilities API client with rate limiting."""

import asyncio
import time
import xml.etree.ElementTree as ET
from typing import Optional
import httpx
import config


class RateLimiter:
    def __init__(self, rps: float):
        self.min_interval = 1.0 / rps if rps > 0 else 0.1
        self.last_request = 0.0
        self._lock = asyncio.Lock()

    async def acquire(self):
        async with self._lock:
            now = time.monotonic()
            wait = self.min_interval - (now - self.last_request)
            if wait > 0:
                await asyncio.sleep(wait)
            self.last_request = time.monotonic()


_limiter = RateLimiter(config.PUBMED_RATE_LIMIT_RPS)


def _base_params() -> dict:
    p = {"db": "pubmed"}
    if config.PUBMED_API_KEY:
        p["api_key"] = config.PUBMED_API_KEY
    return p


async def _get(endpoint: str, params: Optional[dict] = None, max_retries: int = 3) -> str:
    """GET request returning raw text (PubMed returns XML)."""
    base_params = _base_params()
    if params:
        base_params.update(params)
    url = f"{config.PUBMED_BASE}/{endpoint}"
    for attempt in range(max_retries):
        await _limiter.acquire()
        async with httpx.AsyncClient(timeout=config.REQUEST_TIMEOUT) as client:
            resp = await client.get(url, params=base_params)
            if resp.status_code == 429:
                await asyncio.sleep(2 ** (attempt + 1))
                continue
            resp.raise_for_status()
            return resp.text
    raise httpx.HTTPStatusError("Rate limited after retries", request=resp.request, response=resp)


async def _get_json(endpoint: str, params: Optional[dict] = None) -> dict:
    """GET request returning JSON."""
    if params is None:
        params = {}
    params["retmode"] = "json"
    text = await _get(endpoint, params)
    import json
    return json.loads(text)


async def search(query: str, max_results: int = 20, sort: str = "relevance") -> dict:
    """Search PubMed, returns PMIDs."""
    params = {
        "term": query,
        "retmax": min(max_results, 10000),
        "sort": sort,
        "retmode": "json",
    }
    text = await _get("esearch.fcgi", params)
    import json
    return json.loads(text)


async def fetch_abstracts(pmids: list[str]) -> list[dict]:
    """Fetch full records for a list of PMIDs. Returns parsed article data."""
    if not pmids:
        return []
    params = {
        "id": ",".join(pmids[:200]),
        "rettype": "abstract",
        "retmode": "xml",
    }
    xml_text = await _get("efetch.fcgi", params)
    return _parse_pubmed_xml(xml_text)


async def get_summary(pmids: list[str]) -> dict:
    """Get document summaries for PMIDs."""
    params = {
        "id": ",".join(pmids[:200]),
        "retmode": "json",
    }
    return await _get_json("esummary.fcgi", params)


async def find_related(pmid: str) -> dict:
    """Find related articles for a PMID."""
    params = {
        "dbfrom": "pubmed",
        "id": pmid,
        "cmd": "neighbor_score",
        "retmode": "json",
    }
    return await _get_json("elink.fcgi", params)


async def find_citing(pmid: str) -> dict:
    """Find articles that cite a given PMID."""
    params = {
        "dbfrom": "pubmed",
        "id": pmid,
        "linkname": "pubmed_pubmed_citedin",
        "retmode": "json",
    }
    return await _get_json("elink.fcgi", params)


def _parse_pubmed_xml(xml_text: str) -> list[dict]:
    """Parse PubMed XML into structured dicts."""
    articles = []
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return articles

    for article_el in root.findall(".//PubmedArticle"):
        art = {}
        medline = article_el.find("MedlineCitation")
        if medline is None:
            continue

        # PMID
        pmid_el = medline.find("PMID")
        art["pmid"] = pmid_el.text if pmid_el is not None else ""

        # Article data
        article = medline.find("Article")
        if article is None:
            continue

        # Title
        title_el = article.find("ArticleTitle")
        art["title"] = title_el.text if title_el is not None else ""

        # Abstract
        abstract_el = article.find("Abstract")
        if abstract_el is not None:
            parts = []
            for text_el in abstract_el.findall("AbstractText"):
                label = text_el.get("Label", "")
                text = text_el.text or ""
                if label:
                    parts.append(f"{label}: {text}")
                else:
                    parts.append(text)
            art["abstract"] = " ".join(parts)
        else:
            art["abstract"] = ""

        # Authors
        authors = []
        author_list = article.find("AuthorList")
        if author_list is not None:
            for author_el in author_list.findall("Author"):
                last = author_el.findtext("LastName", "")
                first = author_el.findtext("ForeName", "")
                if last:
                    authors.append(f"{first} {last}".strip())
        art["authors"] = authors

        # Journal
        journal_el = article.find("Journal")
        if journal_el is not None:
            art["journal"] = journal_el.findtext("Title", "")
            ji = journal_el.find("JournalIssue")
            if ji is not None:
                art["year"] = ji.findtext("PubDate/Year", "")
                art["volume"] = ji.findtext("Volume", "")
                art["issue"] = ji.findtext("Issue", "")
        else:
            art["journal"] = ""
            art["year"] = ""

        # DOI
        art["doi"] = ""
        for id_el in article.findall("ELocationID"):
            if id_el.get("EIdType") == "doi":
                art["doi"] = id_el.text or ""

        # MeSH terms
        mesh_list = medline.find("MeshHeadingList")
        mesh_terms = []
        if mesh_list is not None:
            for mesh in mesh_list.findall("MeshHeading"):
                desc = mesh.findtext("DescriptorName", "")
                if desc:
                    major = mesh.find("DescriptorName").get("MajorTopicYN", "N")
                    mesh_terms.append({"term": desc, "major": major == "Y"})
        art["mesh_terms"] = mesh_terms

        # Publication types
        pub_types = []
        for pt in article.findall("PublicationTypeList/PublicationType"):
            if pt.text:
                pub_types.append(pt.text)
        art["publication_types"] = pub_types

        articles.append(art)

    return articles
