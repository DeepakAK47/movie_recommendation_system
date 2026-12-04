import numpy as np
import pandas as pd


def recommend_movies(
    selected_title: str,
    movies: pd.DataFrame,
    similarity: np.ndarray,
    movie_indices: dict[str, int],
    limit: int = 5,
) -> list[tuple[str, int]]:
    selected_index = movie_indices[selected_title]
    distances = similarity[selected_index]
    nearest_movies = sorted(
        enumerate(distances),
        key=lambda item: item[1],
        reverse=True,
    )[1 : limit + 1]

    return [
        (
            str(movies.iloc[index]["title"]),
            int(movies.iloc[index]["movie_id"]),
        )
        for index, _ in nearest_movies
    ]
