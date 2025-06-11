from datetime import datetime, date

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


class TestUpdateCompany:
    def test_page_success(self):
        response = client.post(
            "/data/update",
            json={
                "cid": "str",
                "tax_no": "str",
                "pages": [
                    {"url": "https::/example.com", "date": "str", "content": "str"}
                ],
            },
        )
        assert response.status_code == 200

    def test_page_failure(self):
        response = client.post(
            "/data/update", json={"cid": "1", "tax_nom": "1245", "pages": []}
        )
        assert response.status_code == 422

    def test_url_failure(self):
        response = client.post(
            "/data/update",
            json={
                "cid": "str",
                "tax_no": "str",
                "pages": [{"url": "noURL", "date": "str", "content": "str"}],
            },
        )

        assert response.status_code == 400

    def test_all_failure(self):
        response = client.post("/data/update", json={})

        assert response.status_code == 422

    def test_cid_failure(self):
        response = client.post(
            "/data/update",
            json={
                "cid": 1,
                "tax_no": "str",
                "pages": [{"url": ".str", "date": "str", "content": "str"}],
            },
        )
        assert response.status_code == 422
