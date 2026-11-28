
import pandas as pd
import streamlit as st

from src.database import get_connection
@st.cache_data(show_spinner=False)
def load_data():
    """
    Load all tables from SQLite database into Pandas DataFrames.
    """
    conn = get_connection()
    try:
        movies = pd.read_sql_query(
            "SELECT * FROM movies", conn
        )

        genres = pd.read_sql_query(
            "SELECT * FROM genres", conn
        )

        movie_genres = pd.read_sql_query(
            "SELECT * FROM movie_genres", conn
        )

        cast = pd.read_sql_query(
            "SELECT * FROM cast", conn
        )

        crew = pd.read_sql_query(
            "SELECT * FROM crew", conn
        )

        movie_keywords = pd.read_sql_query(
            "SELECT * FROM movie_keywords", conn
        )

    finally:
        conn.close()

    # Convert release_date to datetime
    movies['release_date'] = pd.to_datetime(
        movies['release_date'],
        errors='coerce'
    )

    return {
        'movies': movies,
        'genres': genres,
        'movie_genres': movie_genres,
        'cast': cast,
        'crew': crew,
        'movie_keywords': movie_keywords
    }


if __name__ == "__main__":

    data = load_data()
    print("\nDATA LOADED SUCCESSFULLY")
    
    for table_name, dataframe in data.items():

        print(f"\n{table_name}")
        print("Shape:", dataframe.shape)
        print("Columns:", dataframe.columns.tolist())
