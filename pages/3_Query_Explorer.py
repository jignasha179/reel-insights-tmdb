
import sqlite3
from pathlib import Path
import pandas as pd
import streamlit as st

# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Query Explorer | Reel Insights",
    page_icon="🎬",
    layout="wide"
)

# ==================================================
# 2. DATABASE CONFIGURATION
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "data" / "reel_insights.db"

def get_db_connection():
    """Create a read-only SQLite database connection."""

    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}"
        )

    return sqlite3.connect(
        f"{DB_PATH.as_uri()}?mode=ro",
        uri=True
    )
# ==================================================
# 3. PAGE HEADER
# ==================================================

st.title("🔎 Query Explorer")

st.markdown(
    """
    Explore the TMDB movie database using SQL queries.

    Select a query, apply interactive filters,
    execute SQL and download your results.
    """
)

st.divider()
# ==================================================
# 4. LOAD FILTER OPTIONS FROM DATABASE
# ==================================================

@st.cache_data
def load_filter_options():
    with get_db_connection() as conn:
        # Load available genres
        genres_df = pd.read_sql_query(
            """
            SELECT DISTINCT genre_name
            FROM genres
            ORDER BY genre_name;
            """,
            conn
        )
        # Load available release years
        years_df = pd.read_sql_query(
            """
            SELECT DISTINCT
                strftime('%Y', release_date) AS release_year
            FROM movies
            WHERE release_date IS NOT NULL
            ORDER BY release_year DESC;
            """,
            conn
        )
    genres = genres_df["genre_name"].dropna().tolist()
    years = (
        years_df["release_year"]
        .dropna()
        .astype(str)
        .tolist()
    )
    return genres, years
try:
    genres, years = load_filter_options()

except Exception as e:
    st.error(f"Unable to load filter options: {e}")
    st.stop()

# ==================================================
# 5. PREDEFINED SQL QUERIES
# ==================================================

queries = {
    "Top Highest-Grossing Movies": """
        SELECT
            movie_id,
            title,
            release_date,
            budget,
            revenue,
            popularity
        FROM filtered_movies
        WHERE revenue > 0
        ORDER BY revenue DESC
        LIMIT :limit;
    """,
    "Top Most Profitable Movies": """
        SELECT
            movie_id,
            title,
            budget,
            revenue,
            (revenue - budget) AS profit
        FROM filtered_movies
        WHERE budget > 0
          AND revenue > 0
        ORDER BY profit DESC
        LIMIT :limit;
    """,
    "Top Highest-Rated Movies": """
        SELECT
            movie_id,
            title,
            vote_average,
            vote_count,
            release_date
        FROM filtered_movies
        WHERE vote_average > 0
          AND vote_count > 0
        ORDER BY vote_average DESC, vote_count DESC
        LIMIT :limit;
    """,
    "Movies by Genre": """
        SELECT
            g.genre_name,
            m.title,
            m.release_date,
            m.vote_average,
            m.popularity
        FROM filtered_movies AS m
        INNER JOIN movie_genres AS mg
            ON m.movie_id = mg.movie_id
        INNER JOIN genres AS g
            ON mg.genre_id = g.genre_id
        WHERE (
            :genre = 'All Genres'
            OR g.genre_name = :genre
        )
        ORDER BY
            g.genre_name,
            m.popularity DESC
        LIMIT :limit;
    """,
    "Revenue by Release Year": """
        SELECT
            strftime('%Y', release_date) AS release_year,
            COUNT(*) AS total_movies,
            SUM(revenue) AS total_revenue,
            ROUND(AVG(revenue), 2) AS average_revenue
        FROM filtered_movies
        WHERE revenue > 0
          AND release_date IS NOT NULL
        GROUP BY release_year
        ORDER BY release_year DESC
        LIMIT :limit;
    """,
    "Longest Movies": """
        SELECT
            movie_id,
            title,
            runtime,
            release_date,
            vote_average
        FROM filtered_movies
        WHERE runtime > 0
        ORDER BY runtime DESC
        LIMIT :limit;
    """,

    "Most Popular Movies": """
        SELECT
            movie_id,
            title,
            popularity,
            vote_average,
            vote_count
        FROM filtered_movies
        WHERE popularity > 0
        ORDER BY popularity DESC
        LIMIT :limit;
    """,
    "Movies by ROI": """
        SELECT
            movie_id,
            title,
            budget,
            revenue,
            ROUND(
                ((revenue - budget) * 100.0 / budget),
                2
            ) AS roi_percentage
        FROM filtered_movies
        WHERE budget >= 1000000
          AND revenue > 0
        ORDER BY roi_percentage DESC
        LIMIT :limit;
    """,
    "Most Voted Movies": """
        SELECT
            movie_id,
            title,
            vote_count,
            vote_average,
            popularity
        FROM filtered_movies
        WHERE vote_count > 0
        ORDER BY vote_count DESC
        LIMIT :limit;
    """,
    "Highest-Budget Movies": """
        SELECT
            movie_id,
            title,
            budget,
            revenue,
            release_date
        FROM filtered_movies
        WHERE budget > 0
        ORDER BY budget DESC
        LIMIT :limit;
    """
}
# ==================================================
# 6. QUERY SELECTION
# ==================================================

st.subheader("📋 Select Your SQL Query")
selected_query = st.selectbox(
    "Choose an analytics question:",
    options=list(queries.keys())
)

# ==================================================
# 7. INTERACTIVE FILTERS
# ==================================================

col1, col2, col3 = st.columns(3)
# Genre Filter
with col1:
    selected_genre = st.selectbox(
        "🎭 Select Genre",
        options=["All Genres"] + genres,
        index=0
    )

# Release Year Filter
with col2:
    selected_year = st.selectbox(
        "📅 Select Release Year",
        options=["All Years"] + years,
        index=0
    )

# Number of Results Filter
with col3:
    selected_limit = st.selectbox(
        "🔢 Number of Results",
        options=[5, 10, 20, 50, 100],
        index=1
    )

st.caption(
    "Tip: Select All Genres and All Years to explore the complete dataset."
)


# ==================================================
# 8. BUILD COMPLETE SQL QUERY
# ==================================================

common_cte = """
WITH filtered_movies AS (
    SELECT m.*
    FROM movies AS m
    WHERE
        (
            :release_year = 'All Years'
            OR strftime('%Y', m.release_date) = :release_year
        )
        AND
        (
            :genre = 'All Genres'
            OR EXISTS (
                SELECT 1
                FROM movie_genres AS mg
                INNER JOIN genres AS g
                    ON mg.genre_id = g.genre_id
                WHERE mg.movie_id = m.movie_id
                  AND g.genre_name = :genre

            )
        )
)
"""

selected_sql = (
    common_cte
    + queries[selected_query]
).strip()

# SQL parameters
sql_params = {
    "genre": selected_genre,
    "release_year": selected_year,
    "limit": selected_limit
}

# ==================================================
# 9. DISPLAY SQL QUERY
# ==================================================

with st.expander("💻 View SQL Query", expanded=True):
    st.code(
        selected_sql,
        language="sql"
    )
    st.write("**Applied Parameters:**")
    st.json(sql_params)
# ==================================================
# 10. EXECUTE QUERY
# ==================================================

st.divider()
if st.button(
    "▶ Execute Query",
    type="primary",
    use_container_width=True
):
    try:
        with get_db_connection() as conn:
            result_df = pd.read_sql_query(
                selected_sql,
                conn,
                params=sql_params
            )
        # Save results in session state
        st.session_state["query_result"] = result_df
        st.session_state["query_name"] = selected_query
        st.session_state["query_filters"] = {
            "genre": selected_genre,
            "year": selected_year,
            "limit": selected_limit
        }
        st.success("Query executed successfully!")
    except Exception as e:
        st.error(f"SQL Execution Error: {e}")
        st.session_state.pop("query_result", None)
        st.session_state.pop("query_name", None)
        st.session_state.pop("query_filters", None)

# ==================================================
# 11. DISPLAY QUERY RESULTS
# ==================================================

if (
    "query_result" in st.session_state
    and st.session_state.get("query_name") == selected_query
    and st.session_state.get("query_filters") == {
        "genre": selected_genre,
        "year": selected_year,
        "limit": selected_limit
    }
):

    result_df = st.session_state["query_result"]
    st.divider()
    st.subheader("📊 Query Results")
    # ----------------------------------------------
    # RESULT SUMMARY
    # ----------------------------------------------
    col1, col2 = st.columns(2)
    with col1:
        st.metric(
            "Total Records",
            f"{len(result_df):,}"
        )
    with col2:
        st.metric(
            "Total Columns",
            f"{len(result_df.columns):,}"
        )
    # ----------------------------------------------
    # DISPLAY FILTER SUMMARY
    # ----------------------------------------------

    st.markdown("**Applied Filters**")
    st.write(
        f"Genre: {selected_genre}  |  "
        f"Release Year: {selected_year}  |  "
        f"Results Limit: {selected_limit}"
    )
    # ----------------------------------------------
    # DISPLAY DATAFRAME
    # ----------------------------------------------
    if not result_df.empty:
        st.dataframe(
            result_df,
            use_container_width=True,
            hide_index=True
        )
        # ------------------------------------------
        # DOWNLOAD CSV
        # ------------------------------------------
        csv_data = result_df.to_csv(
            index=False
        ).encode("utf-8")
        st.download_button(
            label="⬇ Download Results as CSV",
            data=csv_data,
            file_name="reel_insights_query_results.csv",
            mime="text/csv",
            use_container_width=True
        )
    else:
        st.warning(
            "No records found for the selected filters."
        )
