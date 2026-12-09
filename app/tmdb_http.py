import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


def create_tmdb_session() -> requests.Session:
    retry_strategy = Retry(
        total=3,
        connect=3,
        read=2,
        status=3,
        backoff_factor=0.5,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=frozenset({"GET"}),
        respect_retry_after_header=True,
    )
    session = requests.Session()
    session.mount("https://", HTTPAdapter(max_retries=retry_strategy))
    return session
