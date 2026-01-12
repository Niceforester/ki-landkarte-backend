from pydantic import BaseModel

from app.shared.data.blacklist_db_model import BlacklistDBModel


class BlacklistResponse(BaseModel):
    urls: list[str]

    @classmethod
    def from_db_model(self, db_models: list[BlacklistDBModel]) -> "BlacklistResponse":
        """
        Convert a list of BlacklistDBModel to a BlacklistResponse model.

        Args:
            db_models: The list of BlacklistDBModels

        Returns:
            An instance of BlacklistResponse
        """
        urls = []
        for model in db_models:
            urls.append(model.url)
        return BlacklistResponse(urls=urls)
