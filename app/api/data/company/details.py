from app.shared.data.company_db_model import CompanyDBModel
from app.shared.data.company_details_model import CompanyDetails
from pymongo.database import Database


def get_company_details_from_db(db: Database, cid: str) -> CompanyDetails | None:
    collection = db["CompanyDBModel"]
    doc = collection.find_one({"_id": cid})
    if not doc:
        return None
    doc["cid"] = doc["_id"]
    company_db_model = CompanyDBModel(**doc)
    return CompanyDetails.from_db_model(company_db_model)
