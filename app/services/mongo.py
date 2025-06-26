from pymongo import MongoClient
from typing import Optional
import os
from app.shared.data.company import CompanyDBModel


class MongoService:
    def __init__(self):
        # MongoDB Connection String from environment or default
        mongo_url = os.getenv("MONGO_URL", "mongodb://localhost:27017")
        self.client = MongoClient(mongo_url)
        self.db = self.client["mydb"]  # Database name from mongo-init.js

    def get_company_by_id(self, company_id: str) -> Optional[CompanyDBModel]:
        """
        Get company details by company ID from CompanyDBModel collection

        Args:
            company_id: The company ID to search for

        Returns:
            CompanyDBModel if found, None otherwise
        """
        try:
            collection = self.db["CompanyDBModel"]
            company_data = collection.find_one({"_id": company_id})

            if company_data:
                # Convert MongoDB _id to id for Pydantic model
                company_data["id"] = company_data.pop("_id")
                return CompanyDBModel(**company_data)

            return None

        except Exception as e:
            print(f"Error fetching company {company_id}: {e}")
            return None

    def close_connection(self):
        """Close MongoDB connection"""
        if self.client:
            self.client.close()


# Singleton instance
mongo_service = MongoService()
