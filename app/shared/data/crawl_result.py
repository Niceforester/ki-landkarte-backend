from pydantic import BaseModel

from app.shared.data.page import Page


class CrawlResultDBModel(BaseModel):
    """
    Lightweight database representation of an crawl result.

    This model is optimized for persistence in MongoDB and therefore
    stores only references to pages instead of embedding full page
    documents. This keeps the stored documents small and avoids
    duplication.

    Attributes:
        tld: domain of the company.
        page_ids: List of page document IDs associated with
            this crawl result. The actual page content is stored
            separately and can be loaded when needed.
    """

    tld: str
    page_ids: list[str]


class CrawlResult(BaseModel):
    """
    In-memory representation of an crawl result for processing.

    This model is used after loading data from the database and
    resolving page references. It contains the full page objects and
    is intended for further processing, not for direct storage in MongoDB.

    Attributes:
        tld: domain of the company
        pages: Fully populated page objects associated
            with this crawl result.
    """

    tld: str
    pages: list[Page]
