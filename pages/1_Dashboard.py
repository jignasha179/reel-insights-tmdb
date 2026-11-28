
import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Reel Insights Dashboard",
    page_icon="🎬",
    layout="wide"
)

st.title("🎬 Reel Insights Dashboard")
st.markdown("Explore movie performance, revenue, genres, ratings and popularity.")


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[1]
DB_PATH = BASE_DIR / "data" / "reel_insights.db"


@st.cache_data(show_spinner=False)
def load_data():
    if not DB_PATH.is_file():
        raise FileNotFoundError(f"Database file not found: {DB_PATH}")

    conn = sqlite3.connect(DB_PATH)
    try:
        movies = pd.read_sql_query("SELECT * FROM movies", conn)
        genres = pd.read_sql_query("SELECT * FROM genres", conn)
        movie_genres = pd.read_sql_query("SELECT * FROM movie_genres", conn)
        cast = pd.read_sql_query("SELECT * FROM cast", conn)
        crew = pd.read_sql_query("SELECT * FROM crew", conn)
    finally:
        conn.close()

    movies["release_date"] = pd.to_datetime(
        movies["release_date"], errors="coerce"
    )

    for column in [
        "budget", "revenue", "runtime", "popularity",
        "vote_average", "vote_count"
    ]:
        movies[column] = pd.to_numeric(
            movies[column], errors="coerce"
        )

    return movies, genres, movie_genres, cast, crew


with st.spinner("Loading dashboard data..."):
    try:
        movies, genres, movie_genres, cast, crew = load_data()
    except (FileNotFoundError, sqlite3.Error, pd.errors.DatabaseError) as error:
        st.error(f"Unable to load dashboard data: {error}")
        st.stop()


# --------------------------------------------------
# PREPARE DATA
# --------------------------------------------------

movies["release_year"] = movies["release_date"].dt.year

movies["profit"] = movies["revenue"] - movies["budget"]

movies["roi"] = (
    movies["profit"] / movies["budget"].replace(0, pd.NA)
) * 100

movie_genre_data = movie_genres.merge(
    genres,
    on="genre_id",
    how="left"
)

movie_genre_data = movie_genre_data.merge(
    movies[["movie_id", "title"]],
    on="movie_id",
    how="inner"
)

available_genres = sorted(
    genres["genre_name"].dropna().unique().tolist()
)
available_languages = ["All"] + sorted(
    movies["original_language"].dropna().unique().tolist()
)
valid_years = movies["release_year"].dropna()
year_min = int(valid_years.min()) if not valid_years.empty else None
year_max = int(valid_years.max()) if not valid_years.empty else None
valid_popularity = movies["popularity"].dropna()
popularity_min = (
    float(valid_popularity.min()) if not valid_popularity.empty else None
)
popularity_max = (
    float(valid_popularity.max()) if not valid_popularity.empty else None
)

if "selected_genres" not in st.session_state:
    st.session_state.selected_genres = []
if "dashboard_selected_language" not in st.session_state:
    st.session_state.dashboard_selected_language = "All"
if "dashboard_min_rating" not in st.session_state:
    st.session_state.dashboard_min_rating = 0.0
if (
    year_min is not None
    and "dashboard_selected_years" not in st.session_state
):
    st.session_state.dashboard_selected_years = (year_min, year_max)
if (
    popularity_min is not None
    and "dashboard_popularity_range" not in st.session_state
):
    st.session_state.dashboard_popularity_range = (
        popularity_min,
        popularity_max
    )


def reset_dashboard_filters():
    st.session_state.selected_genres = []
    st.session_state.dashboard_selected_language = "All"
    st.session_state.dashboard_min_rating = 0.0
    if year_min is not None:
        st.session_state.dashboard_selected_years = (year_min, year_max)
    if popularity_min is not None:
        st.session_state.dashboard_popularity_range = (
            popularity_min,
            popularity_max
        )


selected_genres_for_note = st.session_state.selected_genres
genre_filter_note = ", ".join(selected_genres_for_note) or "All genres"
language_filter_note = (
    "All languages"
    if st.session_state.dashboard_selected_language == "All"
    else st.session_state.dashboard_selected_language
)
rating_filter_note = f"≥ {st.session_state.dashboard_min_rating:.1f}/10"
if year_min is not None:
    selected_years_for_note = st.session_state.dashboard_selected_years
    year_filter_note = (
        f"{selected_years_for_note[0]}–{selected_years_for_note[1]}"
        if selected_years_for_note != (year_min, year_max)
        else f"All ({year_min}–{year_max})"
    )
else:
    year_filter_note = "Unavailable"

if popularity_min is not None:
    selected_popularity_for_note = st.session_state.dashboard_popularity_range
    popularity_filter_note = (
        f"All ({popularity_min:.2f}–{popularity_max:.2f})"
        if selected_popularity_for_note == (popularity_min, popularity_max)
        else (
            f"{selected_popularity_for_note[0]:.2f}–"
            f"{selected_popularity_for_note[1]:.2f}"
        )
    )
else:
    popularity_filter_note = "Unavailable"

filter_note_col, reset_col = st.columns([5, 1], gap="medium")
with filter_note_col:
    st.info(
        "**Current filter values:** "
        f"Genre: {genre_filter_note} | "
        f"Language: {language_filter_note} | "
        f"Minimum rating: {rating_filter_note} | "
        f"Release year: {year_filter_note} | "
        f"Popularity: {popularity_filter_note}"
    )
with reset_col:
    st.button(
        "Reset all filters",
        key="reset_dashboard_filters",
        on_click=reset_dashboard_filters,
        width="stretch"
    )


# --------------------------------------------------
# FILTERS - TOP OF THE PAGE
# --------------------------------------------------

st.subheader("🔎 Dashboard Filters")

selected_genres = st.multiselect(
    "Choose one or more genres",
    options=available_genres,
    key="selected_genres",
    placeholder="Select genres..."
)

filter_col1, filter_col2, filter_col3 = st.columns(3, gap="medium")

with filter_col1:
    selected_language = st.selectbox(
        "Original Language",
        available_languages,
        key="dashboard_selected_language"
    )

with filter_col2:
    min_rating = st.slider(
        "Minimum Rating",
        min_value=0.0,
        max_value=10.0,
        step=0.5,
        key="dashboard_min_rating"
    )

with filter_col3:
    if year_min is not None:
        selected_years = st.slider(
            "Release Year",
            min_value=year_min,
            max_value=year_max,
            key="dashboard_selected_years"
        )
    else:
        selected_years = None


# --------------------------------------------------
# APPLY FILTERS
# --------------------------------------------------

filtered_movies = movies.copy()

if selected_genres:
    genre_movie_ids = movie_genre_data.loc[
        movie_genre_data["genre_name"].isin(selected_genres),
        "movie_id"
    ].unique()

    filtered_movies = filtered_movies[
        filtered_movies["movie_id"].isin(genre_movie_ids)
    ]

if selected_language != "All":
    filtered_movies = filtered_movies[
        filtered_movies["original_language"] == selected_language
    ]

filtered_movies = filtered_movies[
    filtered_movies["vote_average"].fillna(0) >= min_rating
]

if selected_years:
    filtered_movies = filtered_movies[
        filtered_movies["release_year"].between(
            selected_years[0],
            selected_years[1]
        )
    ]

filtered_movie_ids = filtered_movies["movie_id"].unique()

filtered_genres = movie_genre_data[
    movie_genre_data["movie_id"].isin(filtered_movie_ids)
]

filtered_cast = cast[
    cast["movie_id"].isin(filtered_movie_ids)
]

filtered_crew = crew[
    crew["movie_id"].isin(filtered_movie_ids)
]


def format_compact_currency(value):
    if pd.isna(value):
        return "N/A"

    magnitude = abs(value)
    if magnitude >= 1_000_000_000:
        amount, suffix = magnitude / 1_000_000_000, "B"
    elif magnitude >= 1_000_000:
        amount, suffix = magnitude / 1_000_000, "M"
    elif magnitude >= 1_000:
        amount, suffix = magnitude / 1_000, "K"
    else:
        return f"${value:,.0f}"

    sign = "-" if value < 0 else ""
    return f"{sign}${amount:,.2f}{suffix}"


def format_full_currency(value):
    if pd.isna(value):
        return "N/A"
    return f"${value:,.0f}"


def render_chart(figure):
    figure.update_layout(
        autosize=True,
        margin={"l": 20, "r": 20, "t": 55, "b": 20},
        xaxis_automargin=True,
        yaxis_automargin=True,
    )
    st.plotly_chart(
        figure,
        width="stretch",
        config={"responsive": True, "displaylogo": False},
    )


# --------------------------------------------------
# KPI CARDS
# --------------------------------------------------

st.divider()
st.subheader("📊 Key Performance Indicators")

total_movies = len(filtered_movies)

total_revenue = filtered_movies["revenue"].sum(min_count=1)
total_budget = filtered_movies["budget"].sum(min_count=1)

total_profit = (
    filtered_movies["revenue"] - filtered_movies["budget"]
).sum(min_count=1)

average_rating = filtered_movies["vote_average"].mean()
average_runtime = filtered_movies["runtime"].mean()

total_directors = filtered_crew.loc[
    filtered_crew["job"].str.lower() == "director",
    "person_id"
].nunique()

total_genres = filtered_genres["genre_id"].nunique()

kpi1, kpi2, kpi3, kpi4 = st.columns(4, gap="medium")

with kpi1:
    st.metric("🎬 Total Movies", f"{total_movies:,}")

with kpi2:
    st.metric(
        "💰 Total Revenue",
        format_compact_currency(total_revenue)
    )
    st.caption(f"Full amount: {format_full_currency(total_revenue)}")

with kpi3:
    st.metric(
        "💵 Total Budget",
        format_compact_currency(total_budget)
    )
    st.caption(f"Full amount: {format_full_currency(total_budget)}")

with kpi4:
    st.metric(
        "📈 Total Profit",
        format_compact_currency(total_profit)
    )
    st.caption(f"Full amount: {format_full_currency(total_profit)}")

kpi5, kpi6, kpi7, kpi8 = st.columns(4, gap="medium")

kpi5.metric(
    "⭐ Average Rating",
    f"{average_rating:.2f}/10" if pd.notna(average_rating) else "N/A"
)
kpi6.metric(
    "⏱️ Average Runtime",
    f"{average_runtime:.0f} min" if pd.notna(average_runtime) else "N/A"
)
kpi7.metric("🎥 Total Directors", f"{total_directors:,}")
kpi8.metric("🎭 Total Genres", f"{total_genres:,}")


# --------------------------------------------------
# MOVIE INSIGHTS
# --------------------------------------------------

st.divider()
st.subheader("🏆 Movie Insights")

insight1, insight2, insight3 = st.columns(3, gap="medium")

with insight1:
    valid_revenue = filtered_movies.dropna(subset=["revenue"])

    if not valid_revenue.empty:
        highest_revenue_movie = valid_revenue.loc[
            valid_revenue["revenue"].idxmax()
        ]

        st.metric(
            "Highest Revenue Movie",
            highest_revenue_movie["title"],
            f"${highest_revenue_movie['revenue']:,.0f}"
        )
    else:
        st.metric("Highest Revenue Movie", "N/A")

with insight2:
    valid_popularity = filtered_movies.dropna(subset=["popularity"])

    if not valid_popularity.empty:
        popular_movie = valid_popularity.loc[
            valid_popularity["popularity"].idxmax()
        ]

        st.metric(
            "Most Popular Movie",
            popular_movie["title"],
            f"Popularity: {popular_movie['popularity']:.2f}"
        )
    else:
        st.metric("Most Popular Movie", "N/A")

with insight3:
    valid_ratings = filtered_movies.dropna(subset=["vote_average"])

    if not valid_ratings.empty:
        highest_rated_movie = valid_ratings.loc[
            valid_ratings["vote_average"].idxmax()
        ]

        st.metric(
            "Highest Rated Movie",
            highest_rated_movie["title"],
            f"{highest_rated_movie['vote_average']:.1f}/10"
        )
    else:
        st.metric("Highest Rated Movie", "N/A")


# --------------------------------------------------
# BUDGET VS REVENUE ANALYSIS
# --------------------------------------------------

st.divider()
st.subheader("💰 Budget vs Revenue Analysis")

budget_revenue = filtered_movies.dropna(
    subset=["budget", "revenue"]
).copy()

budget_revenue = budget_revenue[
    (budget_revenue["budget"] > 0) &
    (budget_revenue["revenue"] > 0)
]
has_budget_revenue = not budget_revenue.empty
selected_popularity_range = (
    (popularity_min, popularity_max)
    if popularity_min is not None and popularity_max is not None
    else None
)

if (
    not budget_revenue.empty
    and popularity_min is not None
    and popularity_max is not None
    and popularity_min < popularity_max
):
    selected_popularity_range = st.slider(
        "Popularity color range",
        min_value=popularity_min,
        max_value=popularity_max,
        step=0.1,
        key="dashboard_popularity_range",
        help="Adjust either handle to filter movies and update the color scale."
    )
    st.caption(
        "Drag the handles to filter the points; the popularity color scale "
        "updates to the selected range."
    )
    if selected_popularity_range != (popularity_min, popularity_max):
        budget_revenue = budget_revenue[
            budget_revenue["popularity"].between(
                selected_popularity_range[0],
                selected_popularity_range[1]
            )
        ]

if not budget_revenue.empty:
    fig_budget_revenue = px.scatter(
        budget_revenue,
        x="budget",
        y="revenue",
        color="popularity",
        hover_name="title",
        custom_data=["release_year", "vote_average", "popularity"],
        color_continuous_scale="Viridis",
        range_color=(
            selected_popularity_range
            if selected_popularity_range is not None
            and selected_popularity_range != (popularity_min, popularity_max)
            else None
        ),
        labels={
            "budget": "Budget ($)",
            "revenue": "Revenue ($)",
            "popularity": "Popularity"
        },
        title="Movie Budget vs Revenue"
    )

    fig_budget_revenue.update_traces(
        hovertemplate=(
            "<b>%{hovertext}</b><br>"
            "Release year: %{customdata[0]:.0f}<br>"
            "Budget: $%{x:,.0f}<br>"
            "Revenue: $%{y:,.0f}<br>"
            "Rating: %{customdata[1]:.1f}/10<br>"
            "Popularity: %{customdata[2]:.2f}"
            "<extra></extra>"
        )
    )
    fig_budget_revenue.update_layout(
        xaxis_title="Budget ($)",
        yaxis_title="Revenue ($)"
    )

    render_chart(fig_budget_revenue)
else:
    if has_budget_revenue:
        st.info("No movies match the selected popularity range.")
    else:
        st.info("No valid budget and revenue data available.")


# --------------------------------------------------
# TOP 10 MOVIES BY REVENUE
# --------------------------------------------------

st.divider()
st.subheader("🏆 Top 10 Movies by Revenue")

top_revenue = (
    filtered_movies
    .dropna(subset=["revenue"])
    .nlargest(10, "revenue")
    .sort_values("revenue")
)

if not top_revenue.empty:
    fig_top_revenue = px.bar(
        top_revenue,
        x="revenue",
        y="title",
        orientation="h",
        text="revenue",
        title="Top 10 Highest-Grossing Movies"
    )

    fig_top_revenue.update_traces(
        texttemplate="$%{text:,.0f}",
        textposition="outside",
        customdata=top_revenue[["release_year"]].to_numpy(),
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Revenue: $%{x:,.0f}<br>"
            "Release year: %{customdata[0]:.0f}"
            "<extra></extra>"
        )
    )

    fig_top_revenue.update_layout(
        xaxis_title="Revenue ($)",
        yaxis_title="Movie",
        showlegend=False
    )

    render_chart(fig_top_revenue)
else:
    st.info("No revenue data available.")


# --------------------------------------------------
# GENRE DISTRIBUTION - DONUT CHART
# --------------------------------------------------

st.divider()
st.subheader("🎭 Genre Distribution")

genre_counts = (
    filtered_genres
    .groupby("genre_name")["movie_id"]
    .nunique()
    .reset_index(name="movie_count")
    .sort_values("movie_count", ascending=False)
)

if not genre_counts.empty:
    most_common_genre = genre_counts.iloc[0]

    fig_genre = px.pie(
        genre_counts,
        names="genre_name",
        values="movie_count",
        hole=0.45,
        title="Movie Count and Percentage by Genre"
    )

    fig_genre.update_traces(
        textposition="inside",
        textinfo="label+percent",
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Movies: %{value}<br>"
            "Percentage: %{percent}"
            "<extra></extra>"
        )
    )

    render_chart(fig_genre)

    st.success(
        f"Most common genre: **{most_common_genre['genre_name']}** "
        f"({most_common_genre['movie_count']} movies)"
    )
else:
    st.info("No genre data available.")


# --------------------------------------------------
# REVENUE TRENDS BY YEAR
# --------------------------------------------------

st.divider()
st.subheader("📅 Revenue Trends by Year")

revenue_by_year = (
    filtered_movies
    .dropna(subset=["release_year", "revenue"])
    .groupby("release_year")["revenue"]
    .sum()
    .reset_index()
    .sort_values("release_year")
)

if not revenue_by_year.empty:
    fig_revenue_trend = px.line(
        revenue_by_year,
        x="release_year",
        y="revenue",
        markers=True,
        title="Total Movie Revenue by Release Year"
    )

    fig_revenue_trend.update_traces(
        hovertemplate=(
            "Year: %{x:.0f}<br>"
            "Total revenue: $%{y:,.0f}"
            "<extra></extra>"
        )
    )
    fig_revenue_trend.update_layout(
        xaxis_title="Release Year",
        yaxis_title="Total Revenue ($)"
    )

    render_chart(fig_revenue_trend)
else:
    st.info("No yearly revenue data available.")


# --------------------------------------------------
# RATING DISTRIBUTION
# --------------------------------------------------

st.divider()
st.subheader("⭐ Rating Distribution")

rating_data = filtered_movies.dropna(
    subset=["vote_average"]
)

if not rating_data.empty:
    fig_rating = px.histogram(
        rating_data,
        x="vote_average",
        nbins=20,
        title="Distribution of Movie Ratings"
    )

    fig_rating.update_traces(
        hovertemplate=(
            "Rating: %{x:.1f}/10<br>"
            "Movies: %{y}"
            "<extra></extra>"
        )
    )
    fig_rating.update_layout(
        xaxis_title="Vote Average",
        yaxis_title="Number of Movies"
    )

    render_chart(fig_rating)
else:
    st.info("No rating data available.")


# --------------------------------------------------
# POPULARITY VS VOTE COUNT
# --------------------------------------------------

st.divider()
st.subheader("📈 Popularity vs Vote Count")

popularity_data = filtered_movies.dropna(
    subset=["popularity", "vote_count"]
)

if not popularity_data.empty:
    fig_popularity = px.scatter(
        popularity_data,
        x="popularity",
        y="vote_count",
        hover_name="title",
        custom_data=["vote_average"],
        color="vote_average",
        color_continuous_scale="Viridis",
        title="Popularity vs Vote Count"
    )

    fig_popularity.update_traces(
        hovertemplate=(
            "<b>%{hovertext}</b><br>"
            "Popularity: %{x:.2f}<br>"
            "Vote count: %{y:,.0f}<br>"
            "Rating: %{customdata[0]:.1f}/10"
            "<extra></extra>"
        )
    )
    fig_popularity.update_layout(
        xaxis_title="Popularity",
        yaxis_title="Vote Count"
    )

    render_chart(fig_popularity)
else:
    st.info("No popularity and vote count data available.")


# --------------------------------------------------
# TOP 10 DIRECTORS
# --------------------------------------------------

st.divider()
st.subheader("🎬 Top 10 Directors")

directors = filtered_crew[
    filtered_crew["job"].str.lower() == "director"
]

top_directors = (
    directors
    .groupby("person_name")["movie_id"]
    .nunique()
    .reset_index(name="movie_count")
    .nlargest(10, "movie_count")
    .sort_values("movie_count")
)

if not top_directors.empty:
    fig_directors = px.bar(
        top_directors,
        x="movie_count",
        y="person_name",
        orientation="h",
        text="movie_count",
        title="Top 10 Directors by Number of Movies"
    )

    fig_directors.update_traces(
        textposition="inside",
        textangle=0,
        texttemplate="%{x:,.0f}",
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Number of movies: %{x:,.0f}"
            "<extra></extra>"
        )
    )
    fig_directors.update_layout(
        xaxis_title="Number of Movies",
        yaxis_title="Director"
    )

    render_chart(fig_directors)
else:
    st.info("No director data available.")


# --------------------------------------------------
# PROFIT ANALYSIS
# --------------------------------------------------

st.divider()
st.subheader("💵 Profit Analysis")

profit_data = filtered_movies.dropna(
    subset=["budget", "revenue"]
).copy()

profit_data = profit_data[
    (profit_data["budget"] > 0) &
    (profit_data["revenue"] > 0)
]

profit_data["profit"] = (
    profit_data["revenue"] - profit_data["budget"]
)

if not profit_data.empty:
    top_profit = (
        profit_data
        .nlargest(10, "profit")
        .sort_values("profit")
    )

    fig_profit = px.bar(
        top_profit,
        x="profit",
        y="title",
        orientation="h",
        text="profit",
        title="Top 10 Movies by Profit"
    )
    
    fig_profit.update_traces(
        texttemplate='$%{x:,.0f}',
        textposition='inside',
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Profit: $%{x:,.0f}"
            "<extra></extra>"
        )
    )

    fig_profit.update_layout(
        xaxis_title="Profit ($)",
        yaxis_title="Movie"
    )

    render_chart(fig_profit)
else:
    st.info("No valid financial data available.")


# --------------------------------------------------
# ROI ANALYSIS
# --------------------------------------------------

st.divider()
st.subheader("📊 Return on Investment (ROI)")

roi_data = filtered_movies.dropna(
    subset=["budget", "revenue"]
).copy()

roi_data = roi_data[
    (roi_data["budget"] >= 1_000_000) &
    (roi_data["revenue"] > 0)
]

roi_data["profit"] = (
    roi_data["revenue"] - roi_data["budget"]
)

roi_data["roi"] = (
    roi_data["profit"] / roi_data["budget"]
) * 100

top_roi = (
    roi_data
    .nlargest(15, "roi")
    .sort_values("roi")
)

if not top_roi.empty:
    fig_roi = px.bar(
        top_roi,
        x="roi",
        y="title",
        orientation="h",
        text="roi",
        title="Top 15 Movies by ROI (Budget >= $1M)"
    )

    fig_roi.update_traces(
        texttemplate="%{text:.1f}%",
        textposition="outside",
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Return on investment: %{x:.1f}%"
            "<extra></extra>"
        )
    )

    fig_roi.update_layout(
        xaxis_title="Return on Investment (%)",
        yaxis_title="Movie"
    )

    render_chart(fig_roi)
else:
    st.info("No movies meet the ROI analysis criteria.")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()
st.caption("Reel Insights | TMDB Movie Analytics Dashboard")

