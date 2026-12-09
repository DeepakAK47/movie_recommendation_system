import logging

import requests

from config import (
    TMDB_API_KEY,
    TMDB_API_URL,
    TMDB_FALLBACK_POSTER,
    TMDB_IMAGE_BASE_URL,
)

from tmdb_http import create_tmdb_session

logger = logging.getLogger(__name__)

_session = create_tmdb_session()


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
