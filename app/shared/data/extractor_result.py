from typing import List

from pydantic import BaseModel

from app.shared.data.extractor_page import ExtractorPage


class ExtractorResult(BaseModel):
    """
     Represents a company with tax information and associated web pages.

    Attributes:
      cid (str): Company ID of the company.
      tax_no (str): Tax number of the company.
      pages (list[ExtractorPage]): A list of Page objects associated with the company.
          Refer to the ExtractorPage class for details.
    """

    cid: str
    tax_no: str
    pages: List[ExtractorPage]
