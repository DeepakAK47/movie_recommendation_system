import logging

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from config import (
    TMDB_API_KEY,
    TMDB_API_URL,
    TMDB_FALLBACK_POSTER,
    TMDB_IMAGE_BASE_URL,
)


logger = logging.getLogger(__name__)


def _create_session() -> requests.Session:
    retry_strategy = Retry(
        total=3,
        backoff_factor=0.5,
        status_forcelist=[429, 500, 502, 503, 504],
    )
    session = requests.Session()
    session.mount("https://", HTTPAdapter(max_retries=retry_strategy))
    return session


_session = _create_session()


def fetch_poster(movie_id: int) -> str:
    if not TMDB_API_KEY:
        logger.warning("TMDB_API_KEY is not set; using the fallback poster.")
        return TMDB_FALLBACK_POSTER

    try:
        response = _session.get(
            f"{TMDB_API_URL}/{movie_id}",
            params={"api_key": TMDB_API_KEY},
            timeout=10,
        )
        response.raise_for_status()
        poster_path = response.json().get("poster_path")
    except requests.RequestException:
        logger.exception("TMDB poster lookup failed for movie ID %s.", movie_id)
        return TMDB_FALLBACK_POSTER

    if poster_path:
        return f"{TMDB_IMAGE_BASE_URL}{poster_path}"
    return TMDB_FALLBACK_POSTER
