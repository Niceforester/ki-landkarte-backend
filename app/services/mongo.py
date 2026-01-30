import logging
import os
from enum import Enum
from typing import Any, TypeVar, cast

import pymongo
from bson import ObjectId
from pymongo.collection import Collection
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError
from pymongo.results import (
    DeleteResult,
    InsertManyResult,
    InsertOneResult,
)

from app.shared.data.blacklist_db_model import BlacklistDBModel
from app.shared.data.company_db_model import CompanyDBModel
from app.shared.data.company_overview_db_model import CompanyOverviewDBModel
from app.shared.data.crawl_result import CrawlResult, CrawlResultDBModel
from app.shared.data.extractor_result import ExtractorResult, ExtractorResultDBModel
from app.shared.data.page import Page

MONGO_USERNAME = os.getenv("MONGO_USERNAME", "root")
MONGO_PASSWORD = os.getenv("MONGO_PASSWORD", "example")
MONGO_HOST = os.getenv("MONGO_HOST", "localhost")
MONGO_URL = (
    f"mongodb://{MONGO_USERNAME}:{MONGO_PASSWORD}@{MONGO_HOST}:27017/?authSource=admin"
)
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "mydb")


DBModel = TypeVar(
    "DBModel",
    CompanyDBModel,
    CompanyOverviewDBModel,
    BlacklistDBModel,
    Page,
    CrawlResultDBModel,
    ExtractorResultDBModel,
)


class Collections(Enum):
    """
    All the collections supported by MongoDB.
    """

    ExtractorResultDBModel = "ExtractorResultDBModel"
    CompanyOverviewDBModel = "CompanyOverviewDBModel"
    CompanyDBModel = "CompanyDBModel"
    CrawlResultDBModel = "CrawlResultDBModel"
    BlacklistDBModel = "BlacklistDBModel"
    PageDBModel = "PageDBModel"


COLLECTION_MODEL_MAP: dict[Collections, type] = {
    Collections.CompanyDBModel: CompanyDBModel,
    Collections.CompanyOverviewDBModel: CompanyOverviewDBModel,
    Collections.BlacklistDBModel: BlacklistDBModel,
    Collections.PageDBModel: Page,
    Collections.CrawlResultDBModel: CrawlResultDBModel,
    Collections.ExtractorResultDBModel: ExtractorResultDBModel,
}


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
            sanitized[k] = remove_dollars_from_params(v)
        return sanitized

    return value


class DatabaseManager:
    _instance = None
    client: pymongo.MongoClient | None = None
    mydb: Database

    def __del__(self) -> None:
        """
        Closes the database connection when the instance is destroyed.
        """
        if self.client is not None:
            self.client.close()

    def __new__(cls) -> "DatabaseManager":
        """
        Ensures a single instance of DatabaseManager (singleton pattern).

        If no instance exists, a new one is created and connected to MongoDB.
        Otherwise, the existing instance is returned.
        """
        if not cls._instance:
            instance = super(DatabaseManager, cls).__new__(cls)
            try:
                instance.client = pymongo.MongoClient(MONGO_URL)
                instance.mydb = instance.client.get_database(MONGO_DB_NAME)
                cls._instance = instance
                logging.info("Successfully connected to MongoDB.")
            except Exception as e:
                logging.error(f"Failed to connect to MongoDB: {e}")
                raise e
        return cls._instance

    def _read_one_model(
        self, collection: Collections, query: dict[str, Any]
    ) -> DBModel | None:
        """
        Reads a single document from the specified collection.

        Args:
            collection: The collection to read from.
            query: The query to filter documents.

        Returns:
            The found document as a DBModel, or None if no document matches.
        """
        query = remove_dollars_from_params(query)

        db_collection: Collection = self.mydb.get_collection(collection.value)
        result = db_collection.find_one(query)

        if not result:
            logging.info(f"No document found in {collection.value} for query: {query}")
            return None
        logging.info(
            f"Successfully read one document from {collection.value} for query: {query}"
        )

        if "_id" in result:
            result["_id"] = str(result["_id"])

        return COLLECTION_MODEL_MAP[collection](**result) if result else None

    def _read_many_models(
        self, collection: Collections, query: dict[str, Any] | None
    ) -> list[DBModel]:
        """
        Reads multiple documents from the specified collection.

        Args:
            collection: The collection to read from.
            query: The query to filter documents. If None, all documents are returned.

        Returns:
            A list of found documents as DBModels.
        """
        query = remove_dollars_from_params(query)

        db_collection: Collection = self.mydb.get_collection(collection.value)
        results = db_collection.find(query)

        models: list[DBModel] = []
        for result in results:
            if "_id" in result:
                result["_id"] = str(result["_id"])
            models.append(COLLECTION_MODEL_MAP[collection](**result))

        if not models:
            logging.info(f"No documents found in {collection.value} for query: {query}")
        else:
            logging.info(
                f"Successfully read {len(models)} documents from {collection.value} for query: {query}"
            )
        return models

    def _insert_one_model(
        self, collection: Collections, model: DBModel
    ) -> InsertOneResult | None:
        """
        Inserts a single document into the specified collection.

        Args:
            collection: The collection to insert into.
            model: The DBModel to insert.

        Returns:
            An InsertOneResult if successful, or None if a DuplicateKeyError occurs.
        """
        model_document = remove_dollars_from_params(model.model_dump())

        db_collection: Collection = self.mydb.get_collection(collection.value)
        try:
            insert_result: InsertOneResult = db_collection.insert_one(model_document)
            logging.info(
                f"Successfully inserted one document into {collection.value} with id: {insert_result.inserted_id}"
            )
            return insert_result
        except DuplicateKeyError:
            logging.warning(f"Duplicate on insert in {collection.value}")
            return None
        except Exception as e:
            logging.error(f"Failed to insert one document into {collection.value}: {e}")
            return None

    def _insert_many_models(
        self, collection: Collections, models: list[DBModel]
    ) -> InsertManyResult | None:
        """
        Inserts multiple documents into the specified collection.

        Args:
            collection: The collection to insert into.
            models: A list of DBModels to insert.

        Returns:
            An InsertManyResult if successful, or None if a DuplicateKeyError occurs.
        """
        documents = [model.model_dump() for model in models]
        documents = remove_dollars_from_params(documents)

        db_collection: Collection = self.mydb.get_collection(collection.value)
        try:
            insert_results: InsertManyResult = db_collection.insert_many(documents)
            logging.info(
                f"Successfully inserted {len(insert_results.inserted_ids)} documents into {collection.value}"
            )
            return insert_results
        except DuplicateKeyError:
            logging.warning(f"Duplicate on insert in {collection.value}")
            return None
        except Exception as e:
            logging.error(
                f"Failed to insert many documents into {collection.value}: {e}"
            )
            return None

    def _update_one_model(self, collection: Collections, model: DBModel) -> Any:
        """
        Updates or inserts a single document in the specified collection.

        Args:
            collection: The collection to update.
            model: The DBModel to update. It must contain an '_id' field.

        Returns:
            The original document before replacement if found, or None if not found or an error occurs.
        """
        model_document: dict[str, Any] = remove_dollars_from_params(model.model_dump())
        identifier: str = str(model_document.get("_id"))

        db_collection = self.mydb.get_collection(collection.value)
        try:
            update_result = db_collection.find_one_and_replace(
                {"_id": identifier}, model_document, upsert=True, return_document=False
            )
            if update_result:
                logging.info(
                    f"Successfully updated one document in {collection.value} with id: {identifier}"
                )
            else:
                logging.warning(
                    f"No document found to update in {collection.value} with id: {identifier}"
                )
            return update_result
        except Exception as e:
            logging.error(
                f"Failed to update one document in {collection.value} with id: {identifier}: {e}"
            )
            return None

    def _delete_one_model(
        self, collection: Collections, query: dict[str, Any]
    ) -> DeleteResult:
        """
        Deletes a single document from the specified collection.

        Args:
            collection: The collection to delete from.
            query: The query to filter documents for deletion.

        Returns:
            A DeleteResult object.

        Raises:
            Exception: If an error occurs during deletion.
        """
        query = remove_dollars_from_params(query)

        db_collection: Collection = self.mydb.get_collection(collection.value)
        try:
            delete_result: DeleteResult = db_collection.delete_one(query)
            if delete_result.deleted_count == 1:
                logging.info(
                    f"Successfully deleted one document from {collection.value} for query: {query}"
                )
            else:
                logging.warning(
                    f"No document found to delete in {collection.value} for query: {query}"
                )
            return delete_result
        except Exception as e:
            logging.error(
                f"Failed to delete one document from {collection.value} for query: {query}: {e}"
            )
            raise e

    def _delete_many_model(
        self, collection: Collections, query: dict[str, Any]
    ) -> DeleteResult:
        """
        Deletes multiple documents from the specified collection.

        Args:
            collection: The collection to delete from.
            query: The query to filter documents for deletion.

        Returns:
            A DeleteResult object.

        Raises:
            Exception: If an error occurs during deletion.
        """
        query = remove_dollars_from_params(query)

        db_collection: Collection = self.mydb.get_collection(collection.value)
        try:
            delete_result = db_collection.delete_many(query)
            if delete_result.deleted_count > 0:
                logging.info(
                    f"Successfully deleted {delete_result.deleted_count} documents from {collection.value} for query: {query}"
                )
            else:
                logging.warning(
                    f"No documents found to delete in {collection.value} for query: {query}"
                )
            return delete_result
        except Exception as e:
            logging.error(
                f"Failed to delete many documents from {collection.value} for query: {query}: {e}"
            )
            raise

    def read_all_company_overview_db_model(self) -> list[CompanyOverviewDBModel]:
        """
        Reads all CompanyOverviewDBModels from the database.

        Returns:
            A list of all CompanyOverviewDBModels.
        """
        overviews: list[CompanyOverviewDBModel] = self._read_many_models(
            Collections.CompanyOverviewDBModel, None
        )
        logging.info("Successfully read all CompanyOverviewDBModels.")
        return overviews

    def read_company_db_model_from_cid(self, cid: str) -> CompanyDBModel | None:
        """
        Reads a CompanyDBModel from its company ID.

        Args:
            cid: The ID of the CompanyDBModel.

        Returns:
            The CompanyDBModel with a matching company ID, or None if not found.
        """
        company_model: CompanyDBModel | None = self._read_one_model(
            Collections.CompanyDBModel, {"_id": cid}
        )
        if company_model is None:
            logging.warning(f"CompanyDBModel with cid {cid} not found.")
        else:
            logging.info(f"Successfully read CompanyDBModel with cid: {cid}")
        return company_model

    def read_extractor_result_from_tax_no(self, tax_no: str) -> ExtractorResult | None:
        """Reads an ExtractorResult from the given tax number.

        Args:
            tax_no: The tax number of the ExtractorResult.

        Returns:
            The ExtractorResult with the matching tax number, or None if not found.
        """
        extractor_result_db_model: ExtractorResultDBModel | None = cast(
            ExtractorResultDBModel | None,
            self._read_one_model(
                Collections.ExtractorResultDBModel, {"tax_no": tax_no}
            ),
        )

        if extractor_result_db_model is None:
            logging.warning(f"ExtractorResultDBModel with tax_no {tax_no} not found.")
            return None

        extractor_result_pages: list[Page] = self._read_many_models(
            Collections.PageDBModel,
            {
                "_id": {
                    "$in": [ObjectId(pid) for pid in extractor_result_db_model.page_ids]
                }
            },
        )
        logging.info(f"Successfully read ExtractorResult from tax_no: {tax_no}")
        return ExtractorResult(
            cid=extractor_result_db_model.cid,
            tax_no=extractor_result_db_model.tax_no,
            pages=extractor_result_pages,
        )

    def read_extractor_result_from_cid(self, cid: str) -> ExtractorResult | None:
        """Reads an ExtractorResult from the given company ID.

        Args:
            cid: The company ID of the ExtractorResult.

        Returns:
            The ExtractorResult with the matching company ID, or None if not found.
        """
        extractor_result_db_model: ExtractorResultDBModel | None = cast(
            ExtractorResultDBModel | None,
            self._read_one_model(Collections.ExtractorResultDBModel, {"_id": cid}),
        )
        if extractor_result_db_model is None:
            logging.warning(f"ExtractorResultDBModel with cid {cid} not found.")
            return None

        extractor_result_pages: list[Page] = self._read_many_models(
            Collections.PageDBModel,
            {
                "_id": {
                    "$in": [ObjectId(pid) for pid in extractor_result_db_model.page_ids]
                }
            },
        )
        logging.info(f"Successfully read ExtractorResult from cid: {cid}")
        return ExtractorResult(
            cid=extractor_result_db_model.cid,
            tax_no=extractor_result_db_model.tax_no,
            pages=extractor_result_pages,
        )

    def read_crawl_result_db_model_from_reference(
        self, reference: str
    ) -> CrawlResult | None:
        """Reads a CrawlResult from the given reference ID.

        Args:
            reference: The reference of the CrawlResultDBModel

        Returns:
            The CrawlResult with the matching reference, or None if not found.
        """
        crawl_result_db_model: CrawlResultDBModel | None = cast(
            CrawlResultDBModel | None,
            self._read_one_model(
                Collections.CrawlResultDBModel, {"_id": ObjectId(reference)}
            ),
        )
        if crawl_result_db_model is None:
            logging.warning(f"CrawlResultDBModel with reference {reference} not found.")
            return None

        crawl_result_pages: list[Page] = self._read_many_models(
            Collections.PageDBModel,
            {"_id": {"$in": [ObjectId(pid) for pid in crawl_result_db_model.page_ids]}},
        )
        logging.info(f"Successfully read CrawlResult from reference: {reference}")
        return CrawlResult(
            tld=crawl_result_db_model.tld,
            pages=crawl_result_pages,
        )

    def read_company_db_model_search(self, search_query: str) -> list[CompanyDBModel]:
        """
        Reads CompanyDBModels based on a search query.

        Args:
            search_query: The search string to match against various company fields.

        Returns:
            A list of CompanyDBModels matching the search criteria.
        """

        query = None
        if search_query:
            regex_clause = {"$regex": search_query, "$options": "i"}
            query = {
                "$or": [
                    {"description_long": regex_clause},
                    {"description_short": regex_clause},
                    {"name": regex_clause},
                    {"key_facts": regex_clause},
                    {"tags": regex_clause},
                    {
                        "use_cases": {
                            "$elemMatch": {
                                "$or": [
                                    {"title": regex_clause},
                                    {"description": regex_clause},
                                ]
                            }
                        }
                    },
                    {"contact.contact_partner": regex_clause},
                    {"contact.street": regex_clause},
                    {"contact.zip": regex_clause},
                    {"contact.city": regex_clause},
                ]
            }

        company_models: list[CompanyDBModel] = self._read_many_models(
            Collections.CompanyDBModel, query
        )
        if not company_models:
            logging.info(f"No CompanyDBModels found for search query: {search_query}")
        else:
            logging.info(
                f"Successfully found {len(company_models)} CompanyDBModels for search query: {search_query}"
            )
        return company_models

    def read_all_company_db_model(self) -> list[CompanyDBModel]:
        """
        Reads all CompanyDBModels from the database.

        Returns:
            A list of all CompanyDBModels.
        """
        company_db_models: list[CompanyDBModel] = self._read_many_models(
            Collections.CompanyDBModel, None
        )
        logging.info("Successfully read all CompanyDBModels.")
        return company_db_models

    def read_all_blacklist_model(self) -> list[BlacklistDBModel]:
        """
        Reads all BlacklistDBModels from the database.

        Returns:
            A list of BlacklistDBModels.
        """
        blacklist: list[BlacklistDBModel] = self._read_many_models(
            Collections.BlacklistDBModel, None
        )
        logging.info("Successfully read all BlacklistDBModels.")
        return blacklist

    def insert_extractor_result_db_model(
        self, extractor_result: ExtractorResult
    ) -> tuple[bool, str | None]:
        """
        Inserts an ExtractorResult into the ExtractorDBResult collection.

        Args:
            extractor_result: The ExtractorResult which should be inserted.

        Returns:
            A tuple of (bool, str | None) indicating success and the inserted ID.
        """

        page_insert_result: InsertManyResult | None = self._insert_many_models(
            Collections.PageDBModel, extractor_result.pages
        )

        if page_insert_result is None:
            logging.error(
                f"Failed to insert new pages for ExtractorResult with cid: {extractor_result.cid} during update."
            )
            return False, None

        extractor_result_db_model: ExtractorResultDBModel = ExtractorResultDBModel(
            cid=extractor_result.cid,
            tax_no=extractor_result.tax_no,
            page_ids=[str(pid) for pid in page_insert_result.inserted_ids],
        )

        extractor_result_insert_result: InsertOneResult | None = self._insert_one_model(
            Collections.ExtractorResultDBModel, extractor_result_db_model
        )

        if extractor_result_insert_result is None:
            logging.error(
                f"Failed to insert ExtractorResultDBModel with cid: {extractor_result.cid}"
            )
            return False, None

        logging.info(
            f"Successfully inserted ExtractorResult with cid: {extractor_result.cid}"
        )
        return (
            extractor_result_insert_result.acknowledged,
            extractor_result_insert_result.inserted_id,
        )

    def insert_company_db_model(
        self, company_db_model: CompanyDBModel
    ) -> tuple[bool, str | None]:
        """
        Inserts a CompanyModel into the CompanyDBModel collection.

        Args:
            company_db_model: The CompanyDBModel which should be inserted.

        Returns:
            A tuple of (bool, str | None) indicating success and the inserted ID.
        """
        company_model_insert_result: InsertOneResult | None = self._insert_one_model(
            Collections.CompanyDBModel, company_db_model
        )

        if company_model_insert_result is None:
            logging.error(
                f"Failed to insert CompanyDBModel with cid: {company_db_model.cid}"
            )
            return False, None

        logging.info(
            f"Successfully inserted CompanyDBModel with cid: {company_db_model.cid}"
        )
        return (
            company_model_insert_result.acknowledged,
            company_model_insert_result.inserted_id,
        )

    def insert_company_overview_db_model(
        self, company_overview_db_model: CompanyOverviewDBModel
    ) -> tuple[bool, str | None]:
        """
        Inserts a CompanyOverviewDBModel into the CompanyOverviewDBModel collection.

        Args:
            company_overview_db_model: The CompanyOverviewDBModel which should be inserted.

        Returns:
            A tuple of (bool, str | None) indicating success and the inserted ID.
        """
        company_overview_insert_result: InsertOneResult | None = self._insert_one_model(
            Collections.CompanyOverviewDBModel, company_overview_db_model
        )

        if company_overview_insert_result is None:
            logging.error(
                f"Failed to insert CompanyOverviewDBModel with cid: {company_overview_db_model.cid}"
            )
            return False, None

        logging.info(
            f"Successfully inserted CompanyOverviewDBModel with cid: {company_overview_db_model.cid}"
        )
        return (
            company_overview_insert_result.acknowledged,
            company_overview_insert_result.inserted_id,
        )

    def insert_crawl_result_db_model(
        self, crawl_result: CrawlResult
    ) -> tuple[bool, str | None]:
        """Inserts a CrawlResult into the CrawlResultDBModel collection.

        Args:
            crawl_result: The CrawlResult which should be inserted.

        Returns:
            A tuple of (bool, str | None) indicating success and the inserted ID.
        """
        page_insert_result: InsertManyResult | None = self._insert_many_models(
            Collections.PageDBModel, crawl_result.pages
        )

        if page_insert_result is None:
            logging.error(
                f"Failed to insert pages for CrawlResult with tld: {crawl_result.tld}"
            )
            return False, None

        crawl_result_db_model: CrawlResultDBModel = CrawlResultDBModel(
            tld=crawl_result.tld,
            page_ids=[str(pid) for pid in page_insert_result.inserted_ids],
        )

        crawl_result_insert_result: InsertOneResult | None = self._insert_one_model(
            Collections.CrawlResultDBModel, crawl_result_db_model
        )

        if crawl_result_insert_result is None:
            logging.error(
                f"Failed to insert CrawlResultDBModel with tld: {crawl_result.tld}"
            )
            return False, None

        logging.info(f"Successfully inserted CrawlResult with tld: {crawl_result.tld}")
        return (
            crawl_result_insert_result.acknowledged,
            crawl_result_insert_result.inserted_id,
        )

    def insert_blacklist_db_model(
        self, blacklist_db_model: BlacklistDBModel
    ) -> tuple[bool, str | None]:
        """Inserts a BlacklistDBModel into the BlacklistDBModel collection.

        Args:
            blacklist_db_model: The BlacklistDBModel which should be inserted.

        Returns:
            A tuple of (bool, str | None) indicating success and the inserted ID.
        """
        result: InsertOneResult | None = self._insert_one_model(
            Collections.BlacklistDBModel, blacklist_db_model
        )

        if result is None:
            logging.error(
                f"Failed to insert BlacklistDBModel with url: {blacklist_db_model.url}"
            )
            return False, None

        logging.info(
            f"Successfully inserted BlacklistDBModel with url: {blacklist_db_model.url}"
        )
        return result.acknowledged, result.inserted_id

    def update_extractor_result_db_model(
        self, extractor_result: ExtractorResult
    ) -> tuple[bool, str | None]:
        """
        Update an existing ExtractorResult in the database.

        Args:
            extractor_result: ExtractorResult containing new pages and metadata.

        Returns:
            Tuple of (success flag, document _id).
        """
        old_extractor_result: ExtractorResultDBModel | None = cast(
            ExtractorResultDBModel | None,
            self._read_one_model(
                Collections.ExtractorResultDBModel, {"_id": extractor_result.cid}
            ),
        )
        if old_extractor_result is None:
            logging.warning(
                f"ExtractorResultDBModel with cid {extractor_result.cid} not found for update."
            )
            return False, None

        _: DeleteResult = self._delete_many_model(
            Collections.PageDBModel, {"_id": {"$in": old_extractor_result.page_ids}}
        )

        page_insert_result: InsertManyResult | None = self._insert_many_models(
            Collections.PageDBModel, extractor_result.pages
        )

        if page_insert_result is None:
            logging.error(
                f"Failed to insert pages for ExtractorResult with cid: {extractor_result.cid}"
            )
            return False, None

        extractor_result_db_model: ExtractorResultDBModel = ExtractorResultDBModel(
            cid=extractor_result.cid,
            tax_no=extractor_result.tax_no,
            page_ids=[str(pid) for pid in page_insert_result.inserted_ids],
        )

        _ = self._update_one_model(
            Collections.ExtractorResultDBModel, extractor_result_db_model
        )

        logging.info(
            f"Successfully updated ExtractorResult with cid: {extractor_result_db_model.cid}"
        )
        return True, extractor_result_db_model.cid

    def update_company_db_model(
        self, company_model: CompanyDBModel
    ) -> tuple[bool, str | None]:
        """
        Update a CompanyModel in the CompanyDBModel collection.

        Args:
            company_model: The CompanyModel which should be updated.

        Returns:
            True if the update was successful, False otherwise.
        """
        _ = self._update_one_model(Collections.CompanyDBModel, company_model)

        logging.info(
            f"Successfully updated CompanyDBModel with cid: {company_model.cid}"
        )
        return True, company_model.cid

    def update_company_overview_db_model(
        self, company_overview_db_model: CompanyOverviewDBModel
    ) -> tuple[bool, str | None]:
        """
        Update a CompanyOverviewModel in the CompanyOverviewDBModel collection.

        Args:
            company_overview_db_model: The CompanyOverviewModel which should be updated.

        Returns:
            True if the update was successful, False otherwise.
        """
        _ = self._update_one_model(
            Collections.CompanyOverviewDBModel, company_overview_db_model
        )

        logging.info(
            f"Successfully updated CompanyOverviewDBModel with cid: {company_overview_db_model.cid}"
        )
        return True, company_overview_db_model.cid

    def delete_extractor_result_db_model(self, cid: str) -> bool:
        """
        Deletes an ExtractorDBResult from the ExtractorDBResult collection.

        Args:
            cid: The ID of the model to delete.

        Returns:
            True if the document was found and deleted, False otherwise.
        """
        extractor_result: ExtractorResultDBModel | None = cast(
            ExtractorResultDBModel | None,
            self._read_one_model(Collections.ExtractorResultDBModel, {"_id": cid}),
        )
        if extractor_result is None:
            logging.warning(
                f"ExtractorResultDBModel with cid {cid} not found for deletion."
            )
            return False

        page_delete_result: DeleteResult = self._delete_many_model(
            Collections.PageDBModel, {"_id": {"$in": extractor_result.page_ids}}
        )
        if not page_delete_result.acknowledged:
            logging.warning(
                f"Unable to delete pages from ExtractorResult with cid: {extractor_result.cid}"
            )
            return False

        extractor_result_delete_result: DeleteResult = self._delete_one_model(
            Collections.ExtractorResultDBModel, {"_id": cid}
        )

        logging.info(f"Successfully deleted ExtractorResult with cid: {cid}")
        return (
            extractor_result_delete_result.acknowledged
            and extractor_result_delete_result.deleted_count == 1
        )

    def delete_company_db_model(self, cid: str) -> bool:
        """
        Deletes a CompanyDBModel from the CompanyDBModel collection.

        Args:
            cid: The ID of the model to delete.

        Returns:
            True if the deletion was successful, False otherwise.
        """
        result: DeleteResult = self._delete_one_model(
            Collections.CompanyDBModel, {"_id": cid}
        )

        logging.info(f"Successfully deleted CompanyDBModl with cid: {cid}")

        return result.acknowledged and result.deleted_count == 1

    def delete_company_overview_db_model(self, cid: str) -> bool:
        """
        Deletes a CompanyOverviewDBModel from the CompanyOverviewDBModel collection.

        Args:
            cid: The ID of the model to delete.

        Returns:
            True if the deletion was successful, False otherwise.
        """
        result: DeleteResult = self._delete_one_model(
            Collections.CompanyOverviewDBModel, {"_id": cid}
        )

        logging.info(f"Successfully deleted CompanyOverviewDBModel with cid: {cid}")

        return result.acknowledged and result.deleted_count == 1

    def delete_crawl_result_db_model(self, reference: str) -> bool:
        """Deletes a CrawlResultDBModel from the CrawlResultDBModel collection.

        Args:
            reference: The id of the CrawlResultDBModel which should be deleted.

        Returns:
            True if the deletion was successful, False otherwise.
        """
        crawl_result: CrawlResultDBModel | None = cast(
            CrawlResultDBModel | None,
            self._read_one_model(Collections.CrawlResultDBModel, {"_id": reference}),
        )
        if crawl_result is None:
            logging.warning(
                f"CrawlResultDBModel with reference {reference} not found for deletion."
            )
            return False

        page_delete_result: DeleteResult = self._delete_many_model(
            Collections.PageDBModel, {"_id": {"$in": crawl_result.page_ids}}
        )
        if not page_delete_result.acknowledged:
            logging.warning(
                f"Unable to delete pages from CrawlResult tld: {crawl_result.tld}"
            )
            return False

        crawl_result_delete_result: DeleteResult = self._delete_one_model(
            Collections.CrawlResultDBModel, {"_id": reference}
        )
        logging.info(f"Successfully deleted CrawlResult with reference: {reference}")
        return (
            crawl_result_delete_result.acknowledged
            and crawl_result_delete_result.deleted_count == 1
        )

    def delete_all_models(self, cid: str) -> None:
        """
        Deletes all records associated with a given company ID across relevant collections.

        Args:
            cid: The ID of the company to delete.
        """
        logging.info(f"Attempting to delete all models for company ID: {cid}")
        self.delete_extractor_result_db_model(cid)
        self.delete_company_db_model(cid)
        self.delete_company_overview_db_model(cid)
        logging.info(f"Finished attempting to delete all models for company ID: {cid}")
