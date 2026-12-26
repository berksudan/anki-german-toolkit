import http
import unittest.mock

import duden.cli
import requests


def _fetch_duden_page(url: str, *, timeout: int) -> requests.Response:
    response = requests.request("GET", url, timeout=timeout)
    if response.status_code != http.HTTPStatus.NOT_FOUND:
        response.raise_for_status()
    return response


if __name__ == "__main__":
    with unittest.mock.patch.object(requests, "get", _fetch_duden_page):
        duden.cli.main()
