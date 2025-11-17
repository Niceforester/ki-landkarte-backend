from datetime import datetime
from zoneinfo import ZoneInfo

from app.services.mongo import DatabaseManager
from app.shared.data.extractor_page import ExtractorPage
from app.shared.data.extractor_result import ExtractorResult


class ExtractorResultMerger:
    """Utility class for merging or inserting ExtractorResult objects into the database."""

    GERMANY_TZ = ZoneInfo("Europe/Berlin")

    @classmethod
    def process_extractor_result(
        cls, db_manager: DatabaseManager, result: ExtractorResult
    ) -> ExtractorResult:
        """Determines whether to insert or merge an ExtractorResult in the database.

        If the company is new, the result is inserted as a new document.
        If it already exists, the data is merged with existing content and updated in the database.

        Args:
            db_manager: The DatabaseManager instance used to read, insert, or update data.
            result: The ExtractorResult instance containing extracted company data.

        Returns:
            The final ExtractorResult after insertion or merging.
        """
        existing_result = db_manager.read_extractor_db_result_from_cid(result.cid)

        if existing_result:
            merged = cls.merge_extractor_results(existing_result, result)
            db_manager.update_extractor_db_result(merged)
            return merged
        else:
            db_manager.insert_extractor_db_result(result)
            return result

    @classmethod
    def merge_extractor_results(
        cls, existing_result: ExtractorResult, incoming_result: ExtractorResult
    ) -> ExtractorResult:
        """Merges pages from an incoming ExtractorResult into an existing one.

        For each page in the incoming result:
        - If the URL is new, the page is appended.
        - If the URL already exists, its content is concatenated, and the date is updated
          to the current time in the Europe/Berlin timezone.

        Args:
            existing_result: The ExtractorResult already stored in the database.
            incoming_result: The newly received ExtractorResult to merge.

        Returns:
            The merged ExtractorResult instance ready for database update.
        """
        now = datetime.now(cls.GERMANY_TZ)
        existing_pages_map = {p.url: p for p in existing_result.pages}

        for page in incoming_result.pages:
            if page.url in existing_pages_map:
                existing_page: ExtractorPage = existing_pages_map[page.url]
                existing_page.content += "\n" + page.content
                existing_page.date = now  # noqa
            else:
                existing_result.pages.append(page)

        return existing_result
