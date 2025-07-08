from pydantic import BaseModel


class TaxNoModel(BaseModel):
    """
    Data model for searching a company ID by tax number.

    Attributes:
        tax_no (str): The tax number of the company to search for.
    """

    tax_no: str
