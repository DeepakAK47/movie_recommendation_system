# Movie Recommendation System

A content-based movie recommendation web app built with Python and Streamlit.
Choose a movie to get five similar recommendations, browse their posters, and
open a spoiler-light summary and trailer details.

**Live application:** <https://movie-recommendation-system-4hvz.onrender.com/>

## Features

- Recommends movies based on their genres, keywords, cast, crew, and overview.
- Displays recommendation posters fetched from TMDB, with a fallback image if
  one is unavailable.
- Lets you click a recommendation poster to load its TMDB plot overview and
  generate a concise, spoiler-light summary with Groq.
- Shows a YouTube trailer link when TMDB lists a trailer for the movie.
- Uses precomputed model artifacts so the app does not retrain the recommender
  at startup.

## Project workflow

The recommendation model was prepared from the TMDB 5000 movie and credits datasets:

1. Load the movie and credits data from `data/`.
2. Merge both datasets using the movie title.
3. Select useful recommendation features, including genres, keywords, cast, crew, title, and overview.
4. Remove or handle rows with missing overview data.
5. Extract relevant names and the director from the JSON-like cast, crew, genre, and keyword fields.
6. Combine the selected features into a single text field.
7. Normalize multi-word names so related tokens are represented consistently.
8. Apply stemming to reduce related words to a common form.
9. Convert the combined text into numerical vectors.
10. Use cosine similarity to calculate relationships between movies.
11. Save the processed movie data, title index, and similarity matrix in `models/`.
12. Load those saved artifacts in the Streamlit application.

The exploratory work and preprocessing are recorded in
[`notebooks/exploration.ipynb`](notebooks/exploration.ipynb).

## Repository structure

```text
movie_recommendation_system/
├── app/
│   ├── __init__.py               # Application package
│   ├── app.py                    # Streamlit user interface
│   ├── clickable_poster.py       # Clickable poster component
│   ├── config.py                 # Project paths and API configuration
│   ├── model_data.py             # Loading saved model artifacts
│   ├── movie_summary.py          # Groq movie-summary client
│   ├── posters.py                # TMDB poster API client
│   ├── recommendations.py        # Movie recommendation logic
│   ├── styles.css                # Streamlit page styling
│   ├── tmdb_details.py           # TMDB overview and trailer lookup
│   └── tmdb_http.py              # TMDB HTTP session and retry settings
├── data/
│   ├── movies.csv                # Movie metadata
│   └── credits.csv              # Cast and crew metadata
├── models/
│   ├── movie_indices.pkl         # Movie title-to-row index mapping
│   ├── movies.pkl                # Processed movie metadata
│   └── similarity_matrix.pkl     # Precomputed movie similarity scores
├── notebooks/
│   └── exploration.ipynb         # Data exploration and model preparation
├── tests/
│   ├── test_movie_summary.py     # Summary and TMDB client tests
│   └── test_recommendations.py   # Recommendation logic tests
├── requirements.txt              # Python dependencies
├── procfile                      # Render start command
└── setup.sh                      # Streamlit server configuration for deployment
```

## Run the application locally

### 1. Clone the repository

```bash
git clone https://github.com/DeepakAK47/movie_recommendation_system.git
cd movie_recommendation_system
```

### 2. Create and activate a virtual environment

On Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

On macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure movie posters and summaries
The app reads `TMDB_API_KEY` and `GROQ_API_KEY` from a `.env` file in the project root or from the environment. A value set in the environment takes precedence over the `.env` file. For a local setup, create `.env` in the project root with:

```text
TMDB_API_KEY=your_tmdb_api_key
GROQ_API_KEY=your_groq_api_key
```

Recommendations still work without API keys, but TMDB posters use the fallback
image and AI summaries are unavailable unless both keys are configured.

Alternatively, set the key in PowerShell before starting Streamlit:

```powershell
$env:TMDB_API_KEY = "your_tmdb_api_key"
$env:GROQ_API_KEY = "your_groq_api_key"
```

macOS or Linux:

```bash
export TMDB_API_KEY="your_tmdb_api_key"
export GROQ_API_KEY="your_groq_api_key"
```

Do not commit API keys or other secrets to the repository.

### 5. Start Streamlit

```bash
python -m streamlit run app/app.py
```

Open the local URL shown in the terminal, usually <http://localhost:8501>.

## Run the tests

The test suite uses Python's built-in `unittest` runner:

```powershell
python -m unittest discover -s tests -v
```

## Deployment

The project is configured for Render:

- `procfile` starts Streamlit on the port supplied by Render and listens on all interfaces.
- `setup.sh` writes the Streamlit server configuration used during deployment.
- Add `TMDB_API_KEY` as a secret environment variable in the Render service settings if poster images are required.
- Add `GROQ_API_KEY` as a secret environment variable in the Render service settings to enable AI movie summaries.

The deployment start command is:

```text
streamlit run app/app.py --server.port $PORT --server.address 0.0.0.0
```

## Technology stack

- Python
- Streamlit
- Pandas and NumPy
- Cosine similarity and precomputed pickle artifacts
- Requests with retry handling for TMDB poster requests
- Render for deployment

## Notes

- The application currently returns five recommendations for each selected movie.
- The saved files in `models/` are required for the app to start.
- The source CSV files are used for exploration and model preparation; the deployed app reads the saved model artifacts.
- TMDB poster images are fetched at runtime and are not stored in this repository.
