import logging
from urllib.parse import quote

import requests

if __package__:
    from .config import TMDB_API_KEY, TMDB_API_URL
    from .tmdb_http import create_tmdb_session
else:
    from config import TMDB_API_KEY, TMDB_API_URL
    from tmdb_http import create_tmdb_session


logger = logging.getLogger(__name__)
_session = create_tmdb_session()


def _fetch_movie_data(movie_id: int, endpoint: str = "") -> dict:
    if not TMDB_API_KEY:
        raise RuntimeError("TMDB_API_KEY is not configured.")

    url = f"{TMDB_API_URL}/{movie_id}"
    if endpoint:
        url = f"{url}/{endpoint}"

    try:
        response = _session.get(
            url,
            params={"api_key": TMDB_API_KEY},
            timeout=10,
        )
        response.raise_for_status()
        movie_details = response.json()
    except requests.HTTPError as error:
        status_code = error.response.status_code if error.response else "unknown"
        logger.warning(
            "TMDB %s lookup failed for movie ID %s with HTTP %s.",
            endpoint or "details",
            movie_id,
            status_code,
        )
        if status_code in (401, 403):
            raise RuntimeError("TMDB rejected the API key. Check TMDB_API_KEY.") from error
        raise RuntimeError(f"TMDB returned an HTTP {status_code} error.") from error
    except requests.RequestException as error:
        logger.warning(
            "TMDB %s lookup failed for movie ID %s after retries (%s).",
            endpoint or "details",
            movie_id,
            type(error).__name__,
        )
        raise RuntimeError(
            "TMDB is temporarily unreachable. Check your connection and try again."
        ) from error

    if not isinstance(movie_details, dict):
        raise RuntimeError("TMDB returned invalid movie details.")

    return movie_details


def fetch_movie_overview(movie_id: int) -> str:
    movie_details = _fetch_movie_data(movie_id)
    overview = movie_details.get("overview")
    if not isinstance(overview, str) or not overview.strip():
        raise RuntimeError("TMDB does not have a plot overview for this movie.")

    return overview.strip()


def fetch_youtube_trailer_url(movie_id: int) -> str | None:
    videos = _fetch_movie_data(movie_id, "videos").get("results")
    if not isinstance(videos, list):
        raise RuntimeError("TMDB returned invalid movie video details.")

    trailers = [
        video
        for video in videos
        if isinstance(video, dict)
        and video.get("site") == "YouTube"
        and video.get("type") == "Trailer"
        and isinstance(video.get("key"), str)
        and video["key"].strip()
    ]
    if not trailers:
        return None

    trailer = max(
        trailers,
        key=lambda video: (
            video.get("official") is True,
            video.get("iso_639_1") == "en",
            str(video.get("published_at") or ""),
        ),
    )
    return f"https://www.youtube.com/watch?v={quote(trailer['key'].strip(), safe='')}"

