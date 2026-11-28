
from src.queries import (
    get_total_movies,
    get_total_genres,
    get_total_actors,
    get_average_rating,
    get_top_movies_by_revenue,
    get_genre_distribution,
    get_budget_vs_revenue,
    get_highest_grossing_genre
)


# Test filters
filters = {
    "genres": None,
    "start_year": 2000,
    "end_year": 2025,
    "min_rating": 0,
    "language": None
}


print("\n--- DASHBOARD KPI ---")

print("Total Movies:", get_total_movies(**filters))
print("Total Genres:", get_total_genres(**filters))
print("Total Actors:", get_total_actors(**filters))
print("Average Rating:", get_average_rating(**filters))


print("\n--- TOP 10 MOVIES ---")
print(get_top_movies_by_revenue(**filters))


print("\n--- GENRE DISTRIBUTION ---")
print(get_genre_distribution(**filters))


print("\n--- BUDGET VS REVENUE ---")
print(get_budget_vs_revenue(**filters).head())


print("\n--- HIGHEST GROSSING GENRE ---")
print(get_highest_grossing_genre(**filters))
