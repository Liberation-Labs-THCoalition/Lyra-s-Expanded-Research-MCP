"""Data models for Semantic Scholar MCP server."""

import dataclasses
from dataclasses import dataclass, field


@dataclass
class S2Paper:
    paper_id: str = ""
    corpus_id: int = 0
    external_ids: dict = field(default_factory=dict)
    url: str = ""
    title: str = ""
    abstract: str = ""
    venue: str = ""
    publication_venue: dict = field(default_factory=dict)
    year: int = 0
    reference_count: int = 0
    citation_count: int = 0
    influential_citation_count: int = 0
    is_open_access: bool = False
    open_access_pdf: dict = field(default_factory=dict)
    fields_of_study: list[str] = field(default_factory=list)
    s2_fields_of_study: list[dict] = field(default_factory=list)
    publication_types: list[str] = field(default_factory=list)
    publication_date: str = ""
    journal: dict = field(default_factory=dict)
    authors: list[dict] = field(default_factory=list)

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)

    @classmethod
    def from_api(cls, data: dict) -> "S2Paper":
        return cls(
            paper_id=data.get("paperId", ""),
            corpus_id=data.get("corpusId", 0) or 0,
            external_ids=data.get("externalIds") or {},
            url=data.get("url", ""),
            title=data.get("title", ""),
            abstract=data.get("abstract", ""),
            venue=data.get("venue", ""),
            publication_venue=data.get("publicationVenue") or {},
            year=data.get("year", 0) or 0,
            reference_count=data.get("referenceCount", 0) or 0,
            citation_count=data.get("citationCount", 0) or 0,
            influential_citation_count=data.get("influentialCitationCount", 0) or 0,
            is_open_access=data.get("isOpenAccess", False) or False,
            open_access_pdf=data.get("openAccessPdf") or {},
            fields_of_study=data.get("fieldsOfStudy") or [],
            s2_fields_of_study=data.get("s2FieldsOfStudy") or [],
            publication_types=data.get("publicationTypes") or [],
            publication_date=data.get("publicationDate", ""),
            journal=data.get("journal") or {},
            authors=data.get("authors") or [],
        )

    @property
    def arxiv_id(self) -> str:
        return self.external_ids.get("ArXiv", "")


@dataclass
class S2Author:
    author_id: str = ""
    external_ids: dict = field(default_factory=dict)
    url: str = ""
    name: str = ""
    affiliations: list[str] = field(default_factory=list)
    paper_count: int = 0
    citation_count: int = 0
    h_index: int = 0

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)

    @classmethod
    def from_api(cls, data: dict) -> "S2Author":
        return cls(
            author_id=data.get("authorId", ""),
            external_ids=data.get("externalIds") or {},
            url=data.get("url", ""),
            name=data.get("name", ""),
            affiliations=data.get("affiliations") or [],
            paper_count=data.get("paperCount", 0) or 0,
            citation_count=data.get("citationCount", 0) or 0,
            h_index=data.get("hIndex", 0) or 0,
        )
