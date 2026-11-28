
import pandas as pd

from src.database import get_connection


def build_filter_conditions(
    genres=None,
    start_year=None,
    end_year=None,
    min_rating=0.0,
    language=None
):
    """
    Build reusable SQL filter conditions.
    """

    conditions = ["1=1"]
    params = []

    if genres:
        placeholders = ",".join(["?"] * len(genres))

        conditions.append(
            f"""
            EXISTS (
                SELECT 1
                FROM movie_genres mg
                JOIN genres g ON mg.genre_id = g.genre_id
                WHERE mg.movie_id = m.movie_id
                AND g.genre_name IN ({placeholders})
            )
            """
        )

        params.extend(genres)

    if start_year is not None:
        conditions.append(
            "CAST(strftime('%Y', m.release_date) AS INTEGER) >= ?"
        )
        params.append(start_year)

    if end_year is not None:
        conditions.append(
            "CAST(strftime('%Y', m.release_date) AS INTEGER) <= ?"
        )
        params.append(end_year)

    conditions.append("m.vote_average >= ?")
    params.append(min_rating)

    if language:
        conditions.append("m.original_language = ?")
        params.append(language)

    where_clause = " AND ".join(conditions)

    return where_clause, params


def get_total_movies(**filters):
    where, params = build_filter_conditions(**filters)

    query = f"""
        SELECT COUNT(*) AS total_movies
        FROM movies m
        WHERE {where}
    """

    with get_connection() as conn:
        result = pd.read_sql_query(query, conn, params=params)

    return int(result.iloc[0]["total_movies"])


def get_total_genres(**filters):
    where, params = build_filter_conditions(**filters)

    query = f"""
        SELECT COUNT(DISTINCT mg.genre_id) AS total_genres
        FROM movies m
        JOIN movie_genres mg
            ON m.movie_id = mg.movie_id
        WHERE {where}
    """

    with get_connection() as conn:
        result = pd.read_sql_query(query, conn, params=params)

    return int(result.iloc[0]["total_genres"])


def get_total_actors(**filters):
    where, params = build_filter_conditions(**filters)

    query = f"""
        SELECT COUNT(DISTINCT c.cast_row_id) AS total_actors
        FROM "cast" c
        JOIN movies m
            ON c.movie_id = m.movie_id
        WHERE {where}
    """

    with get_connection() as conn:
        result = pd.read_sql_query(query, conn, params=params)

    return int(result.iloc[0]["total_actors"])


def get_average_rating(**filters):
    where, params = build_filter_conditions(**filters)

    query = f"""
        SELECT ROUND(AVG(m.vote_average), 2) AS average_rating
        FROM movies m
        WHERE {where}
    """

    with get_connection() as conn:
        result = pd.read_sql_query(query, conn, params=params)

    return result.iloc[0]["average_rating"]


def get_top_movies_by_revenue(**filters):
    where, params = build_filter_conditions(**filters)

    query = f"""
        SELECT
            m.movie_id,
            m.title,
            m.release_date,
            m.revenue,
            m.vote_average
        FROM movies m
        WHERE {where}
        AND m.revenue > 0
        ORDER BY m.revenue DESC
        LIMIT 10
    """

    with get_connection() as conn:
        return pd.read_sql_query(query, conn, params=params)


def get_genre_distribution(**filters):
    where, params = build_filter_conditions(**filters)

    query = f"""
        SELECT
            g.genre_name,
            COUNT(DISTINCT m.movie_id) AS total_movies
        FROM movies m
        JOIN movie_genres mg
            ON m.movie_id = mg.movie_id
        JOIN genres g
            ON mg.genre_id = g.genre_id
        WHERE {where}
        GROUP BY g.genre_name
        ORDER BY total_movies DESC
    """

    with get_connection() as conn:
        return pd.read_sql_query(query, conn, params=params)


def get_budget_vs_revenue(**filters):
    where, params = build_filter_conditions(**filters)

    query = f"""
        SELECT
            m.title,
            m.budget,
            m.revenue,
            m.vote_average
        FROM movies m
        WHERE {where}
        AND m.budget > 0
        AND m.revenue > 0
    """

    with get_connection() as conn:
        return pd.read_sql_query(query, conn, params=params)


def get_highest_grossing_genre(**filters):
    where, params = build_filter_conditions(**filters)

    query = f"""
        SELECT
            g.genre_name,
            SUM(m.revenue) AS total_revenue
        FROM movies m
        JOIN movie_genres mg
            ON m.movie_id = mg.movie_id
        JOIN genres g
            ON mg.genre_id = g.genre_id
        WHERE {where}
        AND m.revenue > 0
        GROUP BY g.genre_name
        ORDER BY total_revenue DESC
        LIMIT 1
    """

    with get_connection() as conn:
        result = pd.read_sql_query(query, conn, params=params)

    return result
