
import streamlit as st

from src.data_loader import load_data
from src.queries import get_total_movies


# Load database
data = load_data()

movies = data["movies"]
genres = data["genres"]


# Get filter options
genre_options = sorted(
    genres["genre_name"].dropna().unique().tolist()
)

valid_years = movies["release_date"].dt.year.dropna()

if valid_years.empty:
    st.error("No valid release dates found.")
    st.stop()

min_year = int(valid_years.min())
max_year = int(valid_years.max())

language_options = sorted(
    movies["original_language"].dropna().unique().tolist()
)


# Initialise session state
if "selected_genres" not in st.session_state:
    st.session_state.selected_genres = []

if "selected_year_range" not in st.session_state:
    st.session_state.selected_year_range = (
        min_year, max_year
    )

if "minimum_rating" not in st.session_state:
    st.session_state.minimum_rating = 0.0

if "selected_language" not in st.session_state:
    st.session_state.selected_language = "All languages"


# Reset function
def reset_filters():
    st.session_state.selected_genres = []
    st.session_state.selected_year_range = (
        min_year, max_year
    )
    st.session_state.minimum_rating = 0.0
    st.session_state.selected_language = "All languages"


# Page heading
st.title("🎬 Movie Filters")

st.write(
    "Select your preferences to filter movies "
    "across the Reel Insights dashboard."
)

st.divider()


# ----------------------------------------
# GENRE FILTER
# ----------------------------------------

st.subheader("1. Select Movie Genres")

st.multiselect(
    "Choose one or more genres",
    options=genre_options,
    key="selected_genres",
    placeholder="Select genres..."
)


# ----------------------------------------
# RELEASE YEAR FILTER
# ----------------------------------------

st.subheader("2. Release Year")

st.slider(
    "Select release year range",
    min_value=min_year,
    max_value=max_year,
    key="selected_year_range"
)


# ----------------------------------------
# MINIMUM RATING FILTER
# ----------------------------------------

st.subheader("3. Minimum Movie Rating")

st.slider(
    "Minimum rating",
    min_value=0.0,
    max_value=10.0,
    step=0.1,
    key="minimum_rating"
)


# ----------------------------------------
# LANGUAGE FILTER
# ----------------------------------------

st.subheader("4. Original Language")

language_select_options = [
    "All languages"
] + language_options

if st.session_state.selected_language not in language_select_options:
    st.session_state.selected_language = "All languages"

st.selectbox(
    "Select movie language",
    options=language_select_options,
    key="selected_language"
)


st.divider()


# ----------------------------------------
# APPLY FILTERS
# ----------------------------------------

year_range = st.session_state.selected_year_range

filters = {
    "genres": st.session_state.selected_genres or None,
    "start_year": year_range[0],
    "end_year": year_range[1],
    "min_rating": st.session_state.minimum_rating,
    "language": (
        None
        if st.session_state.selected_language == "All languages"
        else st.session_state.selected_language
    )
}


# ----------------------------------------
# FILTER RESULTS
# ----------------------------------------

st.subheader("📊 Filter Results")

total_matching_movies = get_total_movies(**filters)

col1, col2 = st.columns(2)

col1.metric(
    "Movies Matching Filters",
    f"{total_matching_movies:,}"
)

col2.metric(
    "Available Movies",
    f"{len(movies):,}"
)


# Selected filter summary
with st.expander("View Selected Filters"):

    st.write("Genres:", filters["genres"] or "All genres")

    st.write(
        "Release Years:",
        f"{filters['start_year']} - {filters['end_year']}"
    )

    st.write("Minimum Rating:", filters["min_rating"])

    st.write("Language:", filters["language"] or "All languages")


# Reset button
st.button(
    "Reset All Filters",
    on_click=reset_filters,
    type="primary"
)
