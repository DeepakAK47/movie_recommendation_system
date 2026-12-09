import logging

import requests

if __package__:
    from .config import TMDB_API_KEY, TMDB_API_URL
    from .tmdb_http import create_tmdb_session
else:
    from config import TMDB_API_KEY, TMDB_API_URL
    from tmdb_http import create_tmdb_session


logger = logging.getLogger(__name__)
_session = create_tmdb_session()


def fetch_movie_overview(movie_id: int) -> str:
    if not TMDB_API_KEY:
        raise RuntimeError("TMDB_API_KEY is not configured.")

    try:
        response = _session.get(
            f"{TMDB_API_URL}/{movie_id}",
            params={"api_key": TMDB_API_KEY},
            timeout=10,
        )
        response.raise_for_status()
        movie_details = response.json()
    except requests.RequestException as error:
        logger.warning(
            "TMDB movie lookup failed for movie ID %s after retries: %s",
            movie_id,
            error,
        )
        raise RuntimeError(
            "TMDB is temporarily unreachable. Check your connection and try again."
        ) from error

    if not isinstance(movie_details, dict):
        raise RuntimeError("TMDB returned invalid movie details.")

    overview = movie_details.get("overview")
    if not isinstance(overview, str) or not overview.strip():
        raise RuntimeError("TMDB does not have a plot overview for this movie.")

    return overview.strip()

