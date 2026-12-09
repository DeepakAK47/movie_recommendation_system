from html import escape # deal with special characters
from pathlib import Path

import requests
import streamlit as st

from clickable_poster import clickable_poster
from movie_summary import summarize_movie
from tmdb_details import fetch_movie_overview, fetch_youtube_trailer_url
from model_data import load_model
from posters import fetch_poster
from recommendations import recommend_movies


@st.cache_resource # save ram
def load_app_model():
    return load_model()

#========================tab section icon================
st.set_page_config(
    page_title="Movie Recommendation System",
    page_icon=":material/movie:",
    layout="wide",
)

#=======================CSS code=========================
styles = Path(__file__).with_name("styles.css").read_text(encoding="utf-8")
st.markdown(f"<style>{styles}</style>", unsafe_allow_html=True)

movies, similarity, movie_indices = load_app_model()

st.markdown(
    """
    <div class="brand-line">
        <span class="brand-mark"></span>
        <span class="brand-name">FRAME<span class="brand-accent">/</span>FIND</span>
        <span class="brand-divider"></span>
        <span class="brand-note">YOUR PERSONAL MOVIE GUIDE</span>
    </div>
    <section class="hero">
        <p class="hero-kicker">A better kind of movie night</p>
        <h1>Find your next<br><span class="hero-accent">favorite story.</span></h1>
        <p class="hero-copy">
            Pick a film you love. We’ll find five more worth staying in for.
        </p>
    </section>
    """,
    unsafe_allow_html=True,
)

with st.container(border=True):
    st.markdown(
        '<p class="picker-kicker"> &nbsp;  &nbsp; START WITH A MOVIE</p>',
        unsafe_allow_html=True,
    )
    with st.form("movie_picker", border=False):
        selected_movie = st.selectbox(
            "Choose a movie",
            options=movies["title"].tolist(),
            index=None,
            placeholder="Search thousands of movies...",
            label_visibility="collapsed",
        )
        submitted = st.form_submit_button(
            "Search",
            type="primary",
            width="stretch",
        )
    st.caption(f"Explore {len(movies):,} movies · Get your favourite recommendations")

if submitted and selected_movie is None:
    st.warning("Choose a movie first to get your recommendations.")
elif submitted:
    with st.spinner("Finding stories with the same kind of magic..."):
        recommendations = recommend_movies(
            selected_movie,
            movies,
            similarity,
            movie_indices,
        )
        recommendation_cards = [
            {
                "title": title,
                "movie_id": movie_id,
                "poster": fetch_poster(movie_id),
            }
            for title, movie_id in recommendations
        ]
    st.session_state["recommendation_source"] = selected_movie
    st.session_state["recommendation_cards"] = recommendation_cards
    st.session_state["movie_summary_id"] = None
    st.session_state["movie_summary"] = None
    st.session_state["movie_summary_error"] = None
    st.session_state["movie_trailer_url"] = None
    st.session_state["movie_trailer_error"] = None
    st.session_state["movie_trailer_loaded"] = False

if "recommendation_cards" in st.session_state:
    heading, count = st.columns([4, 1], vertical_alignment="center")
    with heading:
        st.markdown(
            '<p class="results-kicker">YOUR PERSONAL LINEUP</p>'
            '<h2 class="results-title">Made for your next movie night.</h2>',
            unsafe_allow_html=True,
        )
        st.markdown(
            "Inspired by "
            f"<strong>{escape(st.session_state['recommendation_source'])}</strong>",
            unsafe_allow_html=True,
        )
    with count:
        st.markdown(
            f'<div class="results-count">{len(st.session_state["recommendation_cards"])} '
            "CURATED PICKS</div>",
            unsafe_allow_html=True,
        )

    cards = st.session_state["recommendation_cards"]
    clicked_movie_id = None
    for row_start in range(0, len(cards), 3):
        row_cards = cards[row_start : row_start + 3]
        columns = st.columns(len(row_cards), gap="medium")
        for rank, (column, card) in enumerate(
            zip(columns, row_cards),
            start=row_start + 1,
        ):
            with column:
                with st.container(border=True, height="stretch"):
                    st.markdown(
                        f'<p class="movie-rank">MATCH &nbsp; {rank:02d}</p>',
                        unsafe_allow_html=True,
                    )
                    poster_result = clickable_poster(
                        card["poster"],
                        card["title"],
                        card["movie_id"],
                        key=f"movie-poster-{card['movie_id']}",
                    )
                    if poster_result.clicked is not None:
                        clicked_movie_id = int(poster_result.clicked)
                    st.markdown(
                        f'<p class="movie-title">{escape(card["title"])}</p>',
                        unsafe_allow_html=True,
                    )

    if clicked_movie_id is not None:
        st.session_state["movie_summary_id"] = clicked_movie_id
        st.session_state["movie_summary"] = None
        st.session_state["movie_summary_error"] = None
        st.session_state["movie_trailer_url"] = None
        st.session_state["movie_trailer_error"] = None
        st.session_state["movie_trailer_loaded"] = False

    summary_movie_id = st.session_state.get("movie_summary_id")
    if summary_movie_id is not None:
        summary_card = next(
            (card for card in cards if card["movie_id"] == summary_movie_id),
            None,
        )
        if summary_card is not None:
            with st.container(border=True):
                st.markdown(f"### {escape(summary_card['title'])}")
                st.markdown("#### AI movie summary")
                if (
                    st.session_state.get("movie_summary") is None
                    and st.session_state.get("movie_summary_error") is None
                ):
                    with st.spinner("Writing a spoiler-light summary..."):
                        try:
                            overview = fetch_movie_overview(summary_movie_id)
                            st.session_state["movie_summary"] = summarize_movie(
                                summary_card["title"],
                                overview,
                            )
                        except (
                            requests.RequestException,
                            RuntimeError,
                        ) as error:
                            st.session_state["movie_summary_error"] = str(error)

                if st.session_state.get("movie_summary_error"):
                    st.error(st.session_state["movie_summary_error"])
                elif st.session_state.get("movie_summary"):
                    st.write(st.session_state["movie_summary"])

                if not st.session_state.get("movie_trailer_loaded", False):
                    with st.spinner("Finding a YouTube trailer..."):
                        try:
                            st.session_state["movie_trailer_url"] = (
                                fetch_youtube_trailer_url(summary_movie_id)
                            )
                        except (
                            requests.RequestException,
                            RuntimeError,
                        ) as error:
                            st.session_state["movie_trailer_error"] = str(error)
                        st.session_state["movie_trailer_loaded"] = True

                trailer_url = st.session_state.get("movie_trailer_url")
                trailer_error = st.session_state.get("movie_trailer_error")
                if trailer_url:
                    st.link_button(
                        "Watch trailer on YouTube",
                        trailer_url,
                        icon=":material/smart_display:",
                    )
                elif trailer_error:
                    st.warning(trailer_error)
                else:
                    st.info("No YouTube trailer is listed for this movie.")
else:
    with st.container(border=True):
        st.markdown(
            '<div class="empty-state">'
            '<span class="empty-icon">✦</span>'
            "<strong>Your next favorite is waiting.</strong>"
            "<span>Choose a movie above and your personalized lineup will appear here.</span>"
            "</div>",
            unsafe_allow_html=True,
        )
