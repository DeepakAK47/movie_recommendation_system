import unittest

import numpy as np
import pandas as pd

from app.recommendations import recommend_movies


class RecommendMoviesTests(unittest.TestCase):
    def test_returns_nearest_movies_without_selected_movie(self):
        movies = pd.DataFrame(
            {
                "movie_id": [10, 20, 30, 40],
                "title": ["Alpha", "Beta", "Gamma", "Delta"],
            }
        )
        similarity = np.array(
            [
                [1.0, 0.9, 0.8, 0.7],
                [0.9, 1.0, 0.6, 0.5],
                [0.8, 0.6, 1.0, 0.4],
                [0.7, 0.5, 0.4, 1.0],
            ]
        )
        movie_indices = {"Alpha": 0, "Beta": 1, "Gamma": 2, "Delta": 3}

        recommendations = recommend_movies(
            "Alpha",
            movies,
            similarity,
            movie_indices,
            limit=2,
        )

        self.assertEqual(recommendations, [("Beta", 20), ("Gamma", 30)])


if __name__ == "__main__":
    unittest.main()
