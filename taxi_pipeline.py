"""dlt pipeline to load NYC taxi data from a paginated REST API."""

from typing import Any, List, Optional

import dlt
from dlt.sources.helpers.requests import Request, Response
from dlt.sources.helpers.rest_client import RESTClient
from dlt.sources.helpers.rest_client.paginators import BasePaginator


class QueryParamPaginator(BasePaginator):
    """Simple page=? paginator that stops on empty pages."""

    def __init__(self, page_param: str = "page", initial_page: int = 1) -> None:
        super().__init__()
        self.page_param = page_param
        self.page = initial_page

    def init_request(self, request: Request) -> None:
        # Set the initial page number (e.g., page=1)
        self.update_request(request)

    def update_state(self, response: Response, data: Optional[List[Any]] = None) -> None:
        # The NYC taxi API returns an empty list when there is no more data
        if not response.json():
            self._has_next_page = False
        else:
            self.page += 1

    def update_request(self, request: Request) -> None:
        if request.params is None:
            request.params = {}
        request.params[self.page_param] = self.page


client = RESTClient(
    base_url="https://us-central1-dlthub-analytics.cloudfunctions.net/",
    paginator=QueryParamPaginator(page_param="page", initial_page=1),
)


@dlt.resource(name="nyc_taxi_trips")
def nyc_taxi_trips():
    """Paginated NYC taxi trips; stops when API returns an empty page."""
    for page in client.paginate("data_engineering_zoomcamp_api"):
        # Each `page` is a PageData object which dlt can load directly
        yield page


@dlt.source
def taxi_rest_api_source() -> dlt.sources.DltSource:
    """dlt source exposing the NYC taxi trips resource."""
    return (nyc_taxi_trips(),)


taxi_pipeline = dlt.pipeline(
    pipeline_name="taxi_pipeline",
    destination="duckdb",
    dataset_name="nyc_taxi_data",
    progress="log",
)


if __name__ == "__main__":
    load_info = taxi_pipeline.run(taxi_rest_api_source())
    print(load_info)  # noqa: T201

