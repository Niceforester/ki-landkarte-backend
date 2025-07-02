from enum import Enum
from typing import List, Optional
import pymongo
from pymongo.database import Database
from app.shared.data.company_model import CompanyModel
from app.shared.data.company_overview_model import CompanyOverviewModel
from app.shared.data.extractor_result import ExtractorResult


class Collections(Enum):
    ExtractorDBResult = "ExtractorDBResult"
    CompanyOverviewDBModel = "CompanyOverviewDBModel"
    CompanyDBModel = "CompanyDBModel"


class DatabaseManager:
    _instance = None
    mydb: Database

    def __del__(self):
        """
        Is closing the database connection, when the class is destroyed.
        """
        if hasattr(self, "client"):
            self.client.close()

    def __new__(cls):
        """
        When no instance exists, a new one will be created. If an instance already exists it returns the one.
        """
        if not cls._instance:
            instance = super(DatabaseManager, cls).__new__(cls)
            instance.client = pymongo.MongoClient("localhost", 27017)
            instance.mydb = instance.client["mydb"]
            cls._instance = instance
        return cls._instance

    def __read_all_from_collection(self, collection: Collections):
        """
        Read all records from collection
        :param collection: The collection to read from
        :return: List of records
        """
        pass

    def __read_with_attr_from_collection(
        self, attr: str, value: str, collection: Collections
    ):
        """
            Read with attribute from collection
        :param attr: The attribute name which should be checked
        :param value: The value of attribute which should be checked
        :param collection: The collection in which the attribute should be checked
        :return: Single record where the value is matching
        """
        pass

    def read_all_company_overview_db_model(self) -> List[CompanyOverviewModel]:
        """
        Read all CompanyOverviewDBModels
        :return: A list of CompanyOverviewDBModels
        """
        collection = self.mydb[Collections.CompanyOverviewDBModel.value]
        results = collection.find()

        company_overviews = []
        for doc in results:
            if "_id" in doc:
                del doc["_id"]
            company_overview = CompanyOverviewModel(**doc)
            company_overviews.append(company_overview)

        return company_overviews

    def read_company_db_model_from_cid(self, cid: str) -> Optional[CompanyModel]:
        """
        Read a CompanyDBModel from the cid
        :param cid: The UUID of the CompanyDBModel
        :return: The CompanyDBModel with a matching cid
        """
        doc = self.mydb[Collections.CompanyDBModel.value].find_one({"_id": cid})
        if doc:
            doc["cid"] = doc.pop("_id")
            return CompanyModel(**doc)
        return None

    def read_extractor_db_result_from_tax_no(self, tax_no: str) -> ExtractorResult:  # type: ignore[empty-body]
        """
        Read an ExtractorDBResult from the given tax_no
        :param tax_no: The tax number of the Company
        :return: The ExtractorDBResult with the matching tax number
        """
        pass

    def read_extractor_db_result_from_cid(self, cid: str) -> ExtractorResult:  # type: ignore[empty-body]
        """
        Read an ExtractorDBResult from the given cid
        :param cid: The tax number of the Company
        :return: The ExtractorDBResult with the matching cid
        """
        pass

    def insert_extractor_db_result(self, extractor_result: ExtractorResult):
        """
        Insert a ExtractorResult into the ExtractorDBResult collection
        :param extractor_result: The ExtractorResult which should be inserted
        """
        pass

    def insert_company_db_model(self, company_model: CompanyModel):
        """
        Insert a CompanyModel into the CompanyDBModel collection
        :param company_model: The CompanyDBModel which should be inserted
        """
        pass

    def insert_company_overview_db_model(
        self, company_overview_model: CompanyOverviewModel
    ):
        """
        Insert a CompanyOverviewModel into the CompanyOverviewDBModel collection
        :param company_overview_model: The CompanyOverviewDBModel which should be inserted
        """
        pass

    def update_extractor_db_result(self, extractor_result: ExtractorResult):
        """
        Update a ExtractorResult in the ExtractorDBResult collection
        :param extractor_result: The ExtractorDBResult which should be updated

        """
        pass

    def update_company_db_model(self, company_model: CompanyModel):
        """
        Update a CompanyModel in the CompanyDBModel collection
        :param company_model: The CompanyModel which should be updated
        """
        pass

    def update_company_overview_db_model(
        self, company_overview_model: CompanyOverviewModel
    ):
        """
        Update a CompanyOverviewModel in the CompanyOverviewDBModel collection
        :param company_overview_model: The CompanyOverviewModel which should be updated
        """
        pass

    def delete_extractor_db_result(self, cid: str):
        """
        Delete a ExtractorDBResult from the ExtractorDBResult collection
        :param cid: The UUID of the ExtractorResult which should be deleted
        """
        pass

    def delete_company_db_model(self, cid: str):
        """
        Delete a CompanyDBModel from the CompanyDBModel collection
        :param cid: The UUID of the ExtractorResult which should be deleted
        """
        pass

    def delete_company_overview_db_model(self, cid: str):
        """
        Delete a CompanyOverviewDBModel from the CompanyOverviewDBModel collection
        :param cid: The UUID of the ExtractorResult which should be deleted
        """
        pass

    def delete_all_models(self, cid: str):
        """
        Delete all record with the matching cid
        :param cid: The UUID of the Company
        """
        pass


# Singleton instance für Kompatibilität mit bisherigen Imports
mongo_service = DatabaseManager()
