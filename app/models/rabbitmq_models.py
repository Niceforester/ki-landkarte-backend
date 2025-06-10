from pydantic import BaseModel
from typing import List, Optional


class CrawlTask(BaseModel):
    tld: str


class Page(BaseModel):
    url: str
    date: str
    html: Optional[str] = None
    content: Optional[str] = None


class CrawlResult(BaseModel):
    tld: str
    pages: List[Page]


class ExtractorResult(BaseModel):
    cid: str
    tax_no: str
    pages: List[Page]


class CompanyContact(BaseModel):
    contact_partner: str = ""
    street: str = ""
    nr: str = ""
    zip: str = ""
    phone: str = ""
    email: str = ""


class CompanyModel(BaseModel):
    cid: str
    tax_no: str
    urls: List[dict]
    logo: str = ""
    name: str = ""
    tags: List[str] = []
    description_long: str = ""
    description_short: str = ""
    use_cases: List[str] = []
    references: List[str] = []
    contact: CompanyContact = CompanyContact()
    last_update: str = ""
    key_facts: List[str] = []
