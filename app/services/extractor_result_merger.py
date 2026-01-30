import logging
from typing import Tuple

from app.services.mongo import DatabaseManager
from app.shared.data.extractor_result import ExtractorResult
from app.shared.data.page import Page


class ExtractorResultMerger:
    """Utility class for merging or inserting ExtractorResult objects into the database."""

    @classmethod
    def process_extractor_result(
        cls, db_manager: DatabaseManager, result: ExtractorResult
    ) -> tuple[str | None, bool]:
        """Determines whether to insert or merge an ExtractorResult in the database.

        If the company is new, the result is inserted as a new document.
        If it already exists, the data is merged with existing content. During the merge:
        - Only page contents that are not already present in the existing result are added
          (based on exact string inequality).
        - The crawl date of existing pages is always updated to the incoming page's date
          when they are seen again, even if the content is unchanged.
        - If the merge does not introduce any new content, the database update is skipped.

        Args:
            db_manager: The DatabaseManager instance used to read, insert, or update data.
            result: The ExtractorResult instance containing extracted company data.

        Returns:
            A tuple of:
            - The final ExtractorResult after insertion or merging.
            - A boolean flag indicating whether any content changes were made (True) or not (False).
        """
        existing_result = db_manager.read_extractor_result_from_cid(result.cid)

        if existing_result:
            merged_result, changed = cls.merge_extractor_results(
                existing_result, result
            )
            _success, ref_id = db_manager.update_extractor_result_db_model(
                merged_result
            )
            return ref_id, changed
        else:
            _success, ref_id = db_manager.insert_extractor_result_db_model(result)
            return ref_id, True

    @classmethod
    def merge_extractor_results(
        cls, existing_result: ExtractorResult, incoming_result: ExtractorResult
    ) -> Tuple[ExtractorResult, bool]:
        """Merges pages from an incoming ExtractorResult into an existing one.

        For each page in the incoming result:
        - If the URL has no content, it will be ignored
        - If the URL is new and has content, the page is appended.
        - If the URL already exists and has content, the page's crawl date is always updated to the
          incoming page's date.
        - In addition, only content that is not in the existing page's
          content is appended. If the incoming content is identical, only the date is
          updated and no content changes are made.

        Args:
            existing_result: The ExtractorResult already stored in the database.
            incoming_result: The newly received ExtractorResult to merge.

        Returns:
            A tuple of:
            - The merged ExtractorResult instance ready for potential database update.
            - A boolean flag indicating whether any content changes were made (True) or not (False).
        """
        existing_pages_map = {p.url: p for p in existing_result.pages}
        changed = False

        for page in incoming_result.pages:
            # pages without content will be ignored
            if not page.content:
                logging.info(
                    "URL=%s of cid=%s is without content; URL is ignored.",
                    page.url,
                    existing_result.cid,
                )
                continue

            if page.url in existing_pages_map:
                existing_page: Page = existing_pages_map[page.url]
                existing_page.date = page.date  # noqa

                if page.content not in existing_page.content:
                    existing_page.content = existing_page.content + "\n" + page.content
                    changed = True
                else:
                    logging.info(
                        "Incoming content for URL=%s of cid=%s is already in "
                        "existing content; updated date only.",
                        page.url,
                        existing_result.cid,
                    )
            else:
                existing_result.pages.append(page)
                changed = True

        return existing_result, changed
