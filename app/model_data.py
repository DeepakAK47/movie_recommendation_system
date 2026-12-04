import pickle

import numpy as np
import pandas as pd

from config import MODELS_DIR


def load_model() -> tuple[pd.DataFrame, np.ndarray, dict[str, int]]:
    with (MODELS_DIR / "movies.pkl").open("rb") as model_file:
        movies = pickle.load(model_file)
    with (MODELS_DIR / "similarity_matrix.pkl").open("rb") as model_file:
        similarity = pickle.load(model_file)
    with (MODELS_DIR / "movie_indices.pkl").open("rb") as model_file:
        movie_indices = pickle.load(model_file)

    return movies, similarity, movie_indices
