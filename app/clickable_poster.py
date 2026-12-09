import streamlit as st


_CLICKABLE_POSTER = st.components.v2.component(
    "clickable_movie_poster",
    html="""
    <button class="poster-button" type="button">
        <img class="poster-image" />
        <span class="poster-hint">Click to get a movie summary</span>
    </button>
    """,
    css="""
    .poster-button {
        position: relative;
        display: block;
        width: 100%;
        aspect-ratio: 2 / 3;
        overflow: hidden;
        padding: 0;
        border: 0;
        border-radius: 12px;
        background: #17181d;
        cursor: pointer;
    }

    .poster-image {
        display: block;
        width: 100%;
        height: 100%;
        object-fit: cover;
        transition: transform 180ms ease;
    }

    .poster-hint {
        position: absolute;
        right: 0;
        bottom: 0;
        left: 0;
        padding: 1.6rem 0.6rem 0.65rem;
        color: #fff;
        background: linear-gradient(transparent, rgba(0, 0, 0, 0.85));
        font: 600 0.78rem/1.3 sans-serif;
        opacity: 0;
        transition: opacity 180ms ease;
    }

    .poster-button:hover .poster-image {
        transform: scale(1.035);
    }

    .poster-button:hover .poster-hint,
    .poster-button:focus-visible .poster-hint {
        opacity: 1;
    }

    .poster-button:focus-visible {
        outline: 3px solid #fb7958;
        outline-offset: 3px;
    }
    """,
    js="""
    export default function (component) {
        const { data, parentElement, setTriggerValue } = component
        const button = parentElement.querySelector(".poster-button")
        const image = parentElement.querySelector(".poster-image")

        if (!button || !image) return

        image.src = data.poster
        image.alt = data.title
        button.setAttribute("aria-label", `Get a summary of ${data.title}`)
        button.onclick = () => setTriggerValue("clicked", data.movie_id)
    }
    """,
)


def clickable_poster(
    poster_url: str,
    title: str,
    movie_id: int,
    *,
    key: str,
):
    return _CLICKABLE_POSTER(
        key=key,
        data={"poster": poster_url, "title": title, "movie_id": movie_id},
        on_clicked_change=lambda: None,
    )
