from fastapi import HTTPException
from starlette.responses import JSONResponse
from app.shared.data.crawl_result import CrawlResult


# ==API endpoint==
def extract_data(crawl_result: CrawlResult):
    """
    extract data from crawl result
    validation of received data:
        if tld is missing or not dot in tld, returns a 400 Bad Request
        if pages is empty or not at least one html in list, returns a 422 Unprocessable Content

    :param crawl_result: input data with domain and a list of crawled pages
    :return JSONResponse: message 'OK' and tld if input is valid
    """
    if not crawl_result.tld or "." not in crawl_result.tld:
        raise HTTPException(status_code=400)
    if not crawl_result.pages or not any(page.html for page in crawl_result.pages):
        raise HTTPException(status_code=422)

    return JSONResponse(
        status_code=200,
        content={
            "message": "OK",
            "tld": crawl_result.tld,
        },
    )
