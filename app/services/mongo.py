from enum import Enum
import os
from typing import List, Union

import pymongo
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError

from app.shared.data.company_overview_db_model import CompanyOverviewDBModel
from app.shared.data.extractor_result import ExtractorResult
from app.shared.data.company_db_model import CompanyDBModel
from app.shared.data.company_details_model import CompanyDetails

"""
# type: ignore[return-value] because Union type is irrelevant
"""

MONGO_USERNAME = os.getenv("MONGO_USERNAME", "root")
MONGO_PASSWORD = os.getenv("MONGO_PASSWORD", "example")
MONGO_HOST = os.getenv("MONGO_HOST", "localhost")


class Collections(Enum):
    """
    All the collections supported by MongoDB
    """

    ExtractorDBResult = "ExtractorDBResult"
    CompanyOverviewDBModel = "CompanyOverviewDBModel"
    CompanyDBModel = "CompanyDBModel"


def _parse_json_to_basemodel(
    document: dict, collection: Collections
) -> CompanyDBModel | CompanyOverviewDBModel | ExtractorResult:
    """
    Converts a JSON document to an ExtractorResult or CompanyModel or CompanyOverviewModel
    :param document: A Json document
    :param collection: The collection to convert to
    :return: ExtractorResult or CompanyModel or CompanyOverviewModel
    """
    if "_id" in document:
        document["cid"] = str(document.pop("_id"))

    match collection.value.__str__():
        case "ExtractorDBResult":
            return ExtractorResult(**document)
        case "CompanyOverviewDBModel":
            return CompanyOverviewDBModel(**document)
        case "CompanyDBModel":
            return CompanyDBModel(**document)
    raise ValueError("Invalid collection")


def _parse_basemodel_to_dbmodel(document: dict) -> dict:
    """
    Converts a BaseModel document to MongoDB document
    :param document: dict of a BaseModel document
    :return: dict of MongoDB document
    """
    if "cid" in document:
        document["_id"] = str(document.pop("cid"))

    return document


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
            instance.client = pymongo.MongoClient(
                f"mongodb://{MONGO_USERNAME}:{MONGO_PASSWORD}@{MONGO_HOST}:27017/mydb?authSource=admin"
            )
            instance.mydb = instance.client["mydb"]
            cls._instance = instance
        return cls._instance

    def __read_all_from_collection(
        self, collection: Collections
    ) -> Union[
        List[ExtractorResult], List[CompanyDBModel], List[CompanyOverviewDBModel]
    ]:
        """
        Read all records from collection
        :param collection: The collection to read from
        :return: List of records
        """
        result: List[
            Union[ExtractorResult, CompanyDBModel, CompanyOverviewDBModel]
        ] = []
        if self._instance is not None:
            db_collection = self._instance.mydb[collection.value.__str__()]

            for record in db_collection.find():
                parsed = _parse_json_to_basemodel(record, collection)
                result.append(parsed)

        return result  # type: ignore[return-value]

    def __read_with_attr_from_collection(
        self, attr: str, value: str, collection: Collections
    ) -> CompanyDBModel | CompanyOverviewDBModel | ExtractorResult | None:
        """
            Read with attribute from collection
        :param attr: The attribute name which should be checked
        :param value: The value of attribute which should be checked
        :param collection: The collection in which the attribute should be checked
        :return: Single record where the value is matching, none if there is no match
        """
        if self._instance is not None:
            db_collection = self._instance.mydb[collection.value.__str__()]
            myquery = {attr: value}
            result = db_collection.find_one(myquery)
            if result is None:
                return None
            return _parse_json_to_basemodel(result, collection)
        return None

    def __insert(self, collection: Collections, document: dict) -> bool:
        """
        Insert document into the collection
        :param collection: The collection in which the attribute should be checked
        :param document: The document to be inserted
        :return: True if the insertion was successful, False otherwise
        """
        if self._instance is not None:
            db_collection = self._instance.mydb[collection.value.__str__()]
            try:
                result = db_collection.insert_one(_parse_basemodel_to_dbmodel(document))
            except DuplicateKeyError:
                print("Duplicate key error")
                return False

            if result.acknowledged:
                return True
            return False
        return False

    def __update(self, collection: Collections, document: dict) -> bool:
        """
        Update document into the collection
        :param collection: The collection in which the attribute should be updated
        :param document: The document to be updated
        :return: True if the update was successful, false otherwise
        """
        self.__delete(collection, str(document.get("cid")))
        if self.__insert(collection, document):
            return True

        return False

    def __delete(self, collection: Collections, cid: str):
        """
        Delete document from the collection
        :param collection: The collection in which the company should be deleted
        :param cid: Company ID
        :return: True if the deletion was successful, false otherwise
        """
        if self._instance is not None:
            db_collection = self._instance.mydb[collection.value.__str__()]
            mquery = {"_id": cid}
            db_collection.delete_one(mquery)

    def read_all_company_overview_db_model(self) -> List[CompanyOverviewDBModel]:
        """
        Read all CompanyOverviewDBModels
        :return: A list of CompanyOverviewDBModels
        """
        return self.__read_all_from_collection(Collections.CompanyOverviewDBModel)  # type: ignore[return-value]

    def read_company_db_model_from_cid(self, cid: str) -> CompanyDBModel | None:
        """
        Read a CompanyDBModel from the cid
        :param cid: The UUID of the CompanyDBModel
        :return: The CompanyDBModel with a matching cid, None if not found
        """

        return self.__read_with_attr_from_collection(
            "_id", cid, Collections.CompanyDBModel
        )  # type: ignore[return-value]

    def read_extractor_db_result_from_tax_no(
        self, tax_no: str
    ) -> ExtractorResult | None:
        """
        Read an ExtractorDBResult from the given tax_no
        :param tax_no: The tax number of the Company
        :return: The ExtractorDBResult with the matching tax number, None if not found
        """
        return self.__read_with_attr_from_collection(
            "tax_no", tax_no, Collections.ExtractorDBResult
        )  # type: ignore[return-value]

    def read_extractor_db_result_from_cid(self, cid: str) -> ExtractorResult | None:
        """
        Read an ExtractorDBResult from the given cid
        :param cid: The tax number of the Company
        :return: The ExtractorDBResult with the matching cid, None if not found
        """
        return self.__read_with_attr_from_collection(
            "_id", cid, Collections.ExtractorDBResult
        )  # type: ignore[return-value]

    def read_company_details_db_model_from_cid(self, cid: str) -> CompanyDetails | None:
        """
        Read a CompanyDetails from the given cid
        :param cid: The UUID of the CompanyDetails
        :return: The CompanyDetails with the matching cid
        """

        company_db_model = self.read_company_db_model_from_cid(cid)
        if company_db_model is None:
            return None
        return CompanyDetails.from_db_model(company_db_model)

    def insert_extractor_db_result(self, extractor_result: ExtractorResult) -> bool:
        """
        Insert a ExtractorResult into the ExtractorDBResult collection
        :param extractor_result: The ExtractorResult which should be inserted
        :return: True if the insertion was successful, False otherwise
        """
        return self.__insert(
            Collections.ExtractorDBResult, extractor_result.model_dump()
        )  # type: ignore[return-value]

    def insert_company_db_model(self, company_db_model: CompanyDBModel) -> bool:
        """
        Insert a CompanyModel into the CompanyDBModel collection
        :param company_db_model: The CompanyDBModel which should be inserted
        :return: True if the insertion was successful, False otherwise
        """
        return self.__insert(Collections.CompanyDBModel, company_db_model.model_dump())

    def insert_company_overview_db_model(
        self, company_overview_db_model: CompanyOverviewDBModel
    ) -> bool:
        """
        Insert a CompanyOverviewDBModel into the CompanyOverviewDBModel collection
        :param company_overview_db_model: The CompanyOverviewDBModel which should be inserted
        :return: True if the insertion was successful, False otherwise
        """
        return self.__insert(
            Collections.CompanyOverviewDBModel, company_overview_db_model.model_dump()
        )

    def update_extractor_db_result(self, extractor_result: ExtractorResult) -> bool:
        """
        Update a ExtractorResult in the ExtractorDBResult collection
        :param extractor_result: The ExtractorDBResult which should be updated
        :return: True if the update was successful, False otherwise

        """
        return self.__update(
            Collections.ExtractorDBResult, extractor_result.model_dump()
        )

    def update_company_db_model(self, company_model: CompanyDBModel) -> bool:
        """
        Update a CompanyModel in the CompanyDBModel collection
        :param company_model: The CompanyModel which should be updated
        :return: True if the update was successful, False otherwise
        """
        return self.__update(Collections.CompanyDBModel, company_model.model_dump())

    def update_company_overview_db_model(
        self, company_overview_db_model: CompanyOverviewDBModel
    ) -> bool:
        """
        Update a CompanyOverviewModel in the CompanyOverviewDBModel collection
        :param company_overview_db_model: The CompanyOverviewModel which should be updated
        :return: True if the update was successful, False otherwise
        """
        return self.__update(
            Collections.CompanyOverviewDBModel, company_overview_db_model.model_dump()
        )

    def delete_extractor_db_result(self, cid: str):
        """
        Delete a ExtractorDBResult from the ExtractorDBResult collection
        :param cid: The UUID of the ExtractorResult which should be deleted
        :return: True if the deletion was successful, False otherwise
        """
        self.__delete(Collections.ExtractorDBResult, cid)

    def delete_company_db_model(self, cid: str):
        """
        Delete a CompanyDBModel from the CompanyDBModel collection
        :param cid: The UUID of the ExtractorResult which should be deleted
        :return: True if the deletion was successful, False otherwise
        """
        self.__delete(Collections.CompanyDBModel, cid)

    def delete_company_overview_db_model(self, cid: str):
        """
        Delete a CompanyOverviewDBModel from the CompanyOverviewDBModel collection
        :param cid: The UUID of the ExtractorResult which should be deleted
        :return: True if the deletion was successful, False otherwise
        """
        self.__delete(Collections.CompanyOverviewDBModel, cid)

    def delete_all_models(self, cid: str):
        """
        Delete all record with the matching cid
        :param cid: The UUID of the Company
        :return: True if the deletion was successful, False otherwise
        """

        self.delete_extractor_db_result(cid)
        self.delete_company_db_model(cid)
        self.delete_company_overview_db_model(cid)
