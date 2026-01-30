from pydantic import BaseModel, ConfigDict, Field

from app.shared.data.page import Page


class ExtractorResultDBModel(BaseModel):
    """
    Lightweight database representation of an extraction result.

    This model is optimized for persistence in MongoDB and therefore
    stores only references to pages instead of embedding full page
    documents. This keeps the stored documents small and avoids
    duplication.

    Attributes:
        cid: Company ID.
        tax_no: Tax number of the company.
        page_ids: List of page document IDs associated with
            this extraction result. The actual page content is stored
            separately and can be loaded when needed.
    """

    cid: str = Field(validation_alias="_id", serialization_alias="_id")
    tax_no: str
    page_ids: list[str]

    model_config = ConfigDict(
        validate_by_alias=True, validate_by_name=True, serialize_by_alias=True
    )


class ExtractorResult(BaseModel):
    """
    In-memory representation of an extraction result for processing.

    This model is used after loading data from the database and
    resolving page references. It contains the full page objects and
    is intended for further processing, not for direct storage in MongoDB.

    Attributes:
        cid: Company ID.
        tax_no : Tax number of the company.
        pages: Fully populated page objects associated
            with this extraction result.
    """

    cid: str
    tax_no: str
    pages: list[Page]
