import logging
import os
import re
from enum import Enum
from typing import Any, Dict, List, Union

import pymongo
from bson import ObjectId
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError

from app.shared.data.blacklist_db_model import BlacklistDBModel
from app.shared.data.company_db_model import CompanyDBModel
from app.shared.data.company_details_model import CompanyDetails
from app.shared.data.company_overview_db_model import CompanyOverviewDBModel
from app.shared.data.crawl_result import CrawlResult
from app.shared.data.extractor_result import ExtractorResult

"""
# type: ignore[return-value] because Union type is irrelevant
"""

MONGO_USERNAME = os.getenv("MONGO_USERNAME", "root")
MONGO_PASSWORD = os.getenv("MONGO_PASSWORD", "example")
MONGO_HOST = os.getenv("MONGO_HOST", "localhost")
MONGO_URL = f"mongodb://{MONGO_USERNAME}:{MONGO_PASSWORD}@{MONGO_HOST}:27017/mydb?authSource=admin"


class Collections(Enum):
    """
    All the collections supported by MongoDB
    """

    ExtractorDBResult = "ExtractorDBResult"
    CompanyOverviewDBModel = "CompanyOverviewDBModel"
    CompanyDBModel = "CompanyDBModel"
    CrawlResultDBModel = "CrawlResultDBModel"
    BlacklistDBModel = "BlacklistDBModel"


def _parse_json_to_basemodel(
    document: dict, collection: Collections
) -> (
    CompanyDBModel
    | CompanyOverviewDBModel
    | ExtractorResult
    | CrawlResult
    | BlacklistDBModel
):
    """
    Converts a JSON document to an ExtractorResult or CompanyModel or CompanyOverviewModel
    :param document: A Json document
    :param collection: The collection to convert to
    :return: ExtractorResult or CompanyModel or CompanyOverviewModel or CrawlResult or BlacklistDBModel
    """
    if collection == Collections.CrawlResultDBModel:
        document.pop("_id", None)

    if "_id" in document:
        document["cid"] = str(document.pop("_id"))

    match collection.value.__str__():
        case "ExtractorDBResult":
            return ExtractorResult(**document)
        case "CompanyOverviewDBModel":
            return CompanyOverviewDBModel(**document)
        case "CompanyDBModel":
            return CompanyDBModel(**document)
        case "CrawlResultDBModel":
            return CrawlResult(**document)
        case "BlacklistDBModel":
            return BlacklistDBModel(**document)
    logging.error("Invalid collection")
    raise ValueError("Invalid collection")


def build_search_query(query_value: str) -> Dict[str, Any]:
    """
    Creates the Search query for MongoDB
    :param query_value: The query value to build
    :return: Search query
    """
    regex_clause = {"$regex": query_value, "$options": "i"}

    return {
        "$or": [
            {"description_long": regex_clause},
            {"description_short": regex_clause},
            {"name": regex_clause},
            {"key_facts": {"$elemMatch": regex_clause}},
            {"use_cases": {"$elemMatch": {"title": regex_clause}}},
            {"use_cases": {"$elemMatch": {"description": regex_clause}}},
            {"tags": {"$elemMatch": regex_clause}},
            {"contact.contact_partner": regex_clause},
            {"contact.street": regex_clause},
            {"contact.zip": regex_clause},
            {"contact.city": regex_clause},
        ]
    }


def _parse_basemodel_to_dbmodel(document: dict) -> dict:
    """
    Converts a BaseModel document to MongoDB document
    :param document: dict of a BaseModel document
    :return: dict of MongoDB document
    """
    if "cid" in document:
        document["_id"] = str(document.pop("cid"))

    return document


def remove_dollars_from_params(value: Any) -> Any:
    """Remove all '$' characters from all parameters passed into DBM methods.

    Args:
        value: Any input value (e.g., str, dict, list, tuple) that may contain '$'.

    Returns:
        The same structure as the input, but with all '$' removed from any strings
        (and also from dict keys, recursively).
    """
    if isinstance(value, str):
        return value.replace("$", "")

    if isinstance(value, list):
        return [remove_dollars_from_params(v) for v in value]

    if isinstance(value, tuple):
        return tuple(remove_dollars_from_params(v) for v in value)

    if isinstance(value, set):
        return {remove_dollars_from_params(v) for v in value}

    if isinstance(value, dict):
        sanitized: dict[Any, Any] = {}
        for k, v in value.items():
            sanitized_key = remove_dollars_from_params(k) if isinstance(k, str) else k
            sanitized[sanitized_key] = remove_dollars_from_params(v)
        return sanitized

    return value


class DatabaseManager:
    _instance = None
    client: pymongo.MongoClient | None = None
    mydb: Database

    def __del__(self) -> None:
        """
        Is closing the database connection, when the class is destroyed.
        """
        if self.client is not None:
            self.client.close()

    def __new__(cls) -> "DatabaseManager":
        """
        When no instance exists, a new one will be created. If an instance already exists it returns the one.
        """
        if not cls._instance:
            instance = super(DatabaseManager, cls).__new__(cls)
            instance.client = pymongo.MongoClient(MONGO_URL)
            instance.mydb = instance.client["mydb"]
            cls._instance = instance
        return cls._instance

    def __read_all_from_collection(
        self, collection: Collections
    ) -> Union[
        List[ExtractorResult],
        List[CompanyDBModel],
        List[CompanyOverviewDBModel],
        List[CrawlResult],
        List[BlacklistDBModel],
    ]:
        """
        Read all records from collection
        :param collection: The collection to read from
        :return: List of records
        """
        result: List[
            Union[
                ExtractorResult,
                CompanyDBModel,
                CompanyOverviewDBModel,
                CrawlResult,
                BlacklistDBModel,
            ]
        ] = []
        if self._instance is not None:
            db_collection = self._instance.mydb[collection.value.__str__()]

            for record in db_collection.find():
                parsed = _parse_json_to_basemodel(record, collection)
                result.append(parsed)

        return result  # type: ignore[return-value]

    def __read_all_with_attr_from_collection(
        self, attr: str, value: str, collection: Collections
    ) -> List[
        CompanyOverviewDBModel
        | CompanyDBModel
        | CrawlResult
        | ExtractorResult
        | BlacklistDBModel
    ]:
        """
        Read all records from collection with attribute from value
        Args:
           attr: The attribute name which should be checked
           value: The value of attribute which should be checked
           collection: The collection in which the attribute should be checked

        Returns: List of records with matching attribute value
        """

        if self._instance is not None:
            attr = remove_dollars_from_params(attr)
            value = remove_dollars_from_params(value)

            db_collection = self._instance.mydb[collection.value.__str__()]
            value = re.escape(value)
            query_value: str = value
            if attr == "description" and collection == Collections.CompanyDBModel:
                myquery = build_search_query(query_value)

            else:
                myquery = {attr: query_value}

            results = db_collection.find(myquery)

            if results is None:
                return []

            parsed = []
            for result in results:
                parsed.append(_parse_json_to_basemodel(result, collection))
            return parsed
        return []

    def __read_with_attr_from_collection(
        self, attr: str, value: str, collection: Collections
    ) -> (
        CompanyDBModel
        | CompanyOverviewDBModel
        | ExtractorResult
        | CrawlResult
        | BlacklistDBModel
        | None
    ):
        """
            Read with attribute from collection
        :param attr: The attribute name which should be checked
        :param value: The value of attribute which should be checked
        :param collection: The collection in which the attribute should be checked
        :return: Single record where the value is matching, none if there is no match
        """
        if self._instance is not None:
            attr = remove_dollars_from_params(attr)
            value = remove_dollars_from_params(value)

            db_collection = self._instance.mydb[collection.value.__str__()]

            query_value: str | ObjectId = value
            if collection == Collections.CrawlResultDBModel:
                query_value = ObjectId(value)
            myquery = {attr: query_value}
            result = db_collection.find_one(myquery)

            if result is None:
                return None
            return _parse_json_to_basemodel(result, collection)
        return None

    def __insert(
        self, collection: Collections, document: dict
    ) -> tuple[bool, str | None]:
        """
        Insert document into the collection
        :param collection: The collection in which the attribute should be checked
        :param document: The document to be inserted
        :return: True if the insertion was successful, False otherwise
        """
        if self._instance is not None:
            document = remove_dollars_from_params(document)

            db_collection = self._instance.mydb[collection.value.__str__()]
            cid_for_log = str(document.get("cid")) if "cid" in document else None
            try:
                result = db_collection.insert_one(_parse_basemodel_to_dbmodel(document))
            except DuplicateKeyError:
                logging.warning(
                    f"Duplicate key on insert in {collection.value}: cid={cid_for_log}"
                )
                return False, None

            if result.acknowledged:
                logging.info(
                    f"Inserted into {collection.value}: cid={cid_for_log or result.inserted_id}"
                )
                return True, result.inserted_id
            logging.error(
                f"Insert not acknowledged in {collection.value}: cid={cid_for_log}"
            )
            return False, None
        return False, None

    def __update(
        self, collection: Collections, document: dict
    ) -> tuple[bool, str | None]:
        """
        Update document into the collection
        :param collection: The collection in which the attribute should be updated
        :param document: The document to be updated
        :return: True if the update was successful, false otherwise
        """
        document = remove_dollars_from_params(document)

        cid_for_log = str(document.get("cid"))
        self.__delete(collection, str(document.get("cid")))
        ok, inserted_id = self.__insert(collection, document)
        if ok:
            logging.info(
                "Updated in %s: cid=%s",
                collection.value,
                cid_for_log,
            )
        else:
            logging.error("Update failed in %s: cid=%s", collection.value, cid_for_log)
        return ok, inserted_id

    def __delete(self, collection: Collections, cid: str) -> None:
        """
        Delete document from the collection
        :param collection: The collection in which the company should be deleted
        :param cid: Company ID
        :return: True if the deletion was successful, false otherwise
        """
        if self._instance is not None:
            cid = remove_dollars_from_params(cid)

            db_collection = self._instance.mydb[collection.value.__str__()]

            query_value: str | ObjectId = cid
            if collection == Collections.CrawlResultDBModel:
                query_value = ObjectId(cid)
            mquery = {"_id": query_value}
            result = db_collection.delete_one(mquery)
            if result.acknowledged:
                # acknowledged can be true even if 0 were deleted;
                logging.info(
                    f"Deleted from {collection.value}: cid={cid}, deleted_count={result.deleted_count}"
                )
            else:
                logging.error(
                    f"Delete not acknowledged in {collection.value}: cid={cid}"
                )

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

    def read_company_crawl_result_db_model_from_reference(
        self, reference: str
    ) -> CrawlResult | None:
        """Read a CrawlResult from the given reference
        Args:
            reference: The reference of the Company

        Returns:
            The CrawlResult with the matching reference
        """
        return self.__read_with_attr_from_collection(
            "_id", reference, Collections.CrawlResultDBModel
        )  # type: ignore[return-value]

    def read_company_db_model_search(self, search_query: str) -> List[CompanyDBModel]:
        """
        Read a CompanyDBModel from the given search query
        Args:
            search_query: The search description of the Company

        Returns: CompanyDBModel with the matching reference

        """
        search_query = remove_dollars_from_params(search_query)

        if search_query == "":
            return self.__read_all_from_collection(Collections.CompanyDBModel)  # type: ignore[return-value]
        return self.__read_all_with_attr_from_collection(
            "description", search_query, Collections.CompanyDBModel
        )  # type: ignore[return-value]

    def read_all_blacklist_model(self) -> List[BlacklistDBModel]:
        """
        Read all BlacklistDBModels

        Returns:
            A list of BlacklistDBModels
        """
        return self.__read_all_from_collection(Collections.BlacklistDBModel)  # type: ignore[return-value]

    def insert_extractor_db_result(
        self, extractor_result: ExtractorResult
    ) -> tuple[bool, str | None]:
        """
        Insert a ExtractorResult into the ExtractorDBResult collection
        :param extractor_result: The ExtractorResult which should be inserted
        :return: True if the insertion was successful, False otherwise
        """
        return self.__insert(
            Collections.ExtractorDBResult, extractor_result.model_dump()
        )

    def insert_company_db_model(
        self, company_db_model: CompanyDBModel
    ) -> tuple[bool, str | None]:
        """
        Insert a CompanyModel into the CompanyDBModel collection
        :param company_db_model: The CompanyDBModel which should be inserted
        :return: True if the insertion was successful, False otherwise
        """
        return self.__insert(Collections.CompanyDBModel, company_db_model.model_dump())

    def insert_company_overview_db_model(
        self, company_overview_db_model: CompanyOverviewDBModel
    ) -> tuple[bool, str | None]:
        """
        Insert a CompanyOverviewDBModel into the CompanyOverviewDBModel collection
        :param company_overview_db_model: The CompanyOverviewDBModel which should be inserted
        :return: True if the insertion was successful, False otherwise
        """
        return self.__insert(
            Collections.CompanyOverviewDBModel, company_overview_db_model.model_dump()
        )

    def insert_crawl_result_db_model(
        self, crawl_result: CrawlResult
    ) -> tuple[bool, str | None]:
        """Insert a CrawlResult into the CrawlResultDBModel collection
        Args:
            crawl_result: The CrawlResult which should be inserted

        Returns:
            True if the insertion was successful, False otherwise

        """

        return self.__insert(Collections.CrawlResultDBModel, crawl_result.model_dump())

    def insert_blacklist_db_model(
        self, blacklist_db_model: BlacklistDBModel
    ) -> tuple[bool, str | None]:
        """Insert a BlacklistDBModel into the BlacklistDBModel collection
        Args:
            blacklist_db_model: The BlacklistDBModel which should be inserted
        Returns:
            True if the insertion was successful, False otherwise
        """
        return self.__insert(
            Collections.BlacklistDBModel, blacklist_db_model.model_dump()
        )

    def update_extractor_db_result(
        self, extractor_result: ExtractorResult
    ) -> tuple[bool, str | None]:
        """
        Update a ExtractorResult in the ExtractorDBResult collection
        :param extractor_result: The ExtractorDBResult which should be updated
        :return: True if the update was successful, False otherwise

        """
        return self.__update(
            Collections.ExtractorDBResult, extractor_result.model_dump()
        )

    def update_company_db_model(
        self, company_model: CompanyDBModel
    ) -> tuple[bool, str | None]:
        """
        Update a CompanyModel in the CompanyDBModel collection
        :param company_model: The CompanyModel which should be updated
        :return: True if the update was successful, False otherwise
        """
        return self.__update(Collections.CompanyDBModel, company_model.model_dump())

    def update_company_overview_db_model(
        self, company_overview_db_model: CompanyOverviewDBModel
    ) -> tuple[bool, str | None]:
        """
        Update a CompanyOverviewModel in the CompanyOverviewDBModel collection
        :param company_overview_db_model: The CompanyOverviewModel which should be updated
        :return: True if the update was successful, False otherwise
        """
        return self.__update(
            Collections.CompanyOverviewDBModel, company_overview_db_model.model_dump()
        )

    def delete_extractor_db_result(self, cid: str) -> None:
        """
        Delete a ExtractorDBResult from the ExtractorDBResult collection
        :param cid: The UUID of the ExtractorResult which should be deleted
        :return: True if the deletion was successful, False otherwise
        """
        self.__delete(Collections.ExtractorDBResult, cid)

    def read_all_company_db_model(self) -> List[CompanyDBModel]:
        """
        Read all CompanyDBModels
        :return: A list of CompanyDBModels
        """
        return self.__read_all_from_collection(Collections.CompanyDBModel)  # type: ignore[return-value]

    def delete_company_db_model(self, cid: str) -> None:
        """
        Delete a CompanyDBModel from the CompanyDBModel collection
        :param cid: The UUID of the ExtractorResult which should be deleted
        :return: True if the deletion was successful, False otherwise
        """
        self.__delete(Collections.CompanyDBModel, cid)

    def delete_company_overview_db_model(self, cid: str) -> None:
        """
        Delete a CompanyOverviewDBModel from the CompanyOverviewDBModel collection
        :param cid: The UUID of the ExtractorResult which should be deleted
        :return: True if the deletion was successful, False otherwise
        """
        self.__delete(Collections.CompanyOverviewDBModel, cid)

    def delete_crawl_result_db_model(self, reference: str) -> None:
        """Delete a CrawlResultDBModel from the CrawlResultDBModel collection
        Args:
            reference: The UUID of the CrawlResultDBModel which should be deleted

        Returns:
            True if the deletion was successful, False otherwise
        """
        self.__delete(Collections.CrawlResultDBModel, reference)

    def delete_all_models(self, cid: str) -> None:
        """
        Delete all record with the matching cid
        :param cid: The UUID of the Company
        :return: True if the deletion was successful, False otherwise
        """

        self.delete_extractor_db_result(cid)
        self.delete_company_db_model(cid)
        self.delete_company_overview_db_model(cid)
