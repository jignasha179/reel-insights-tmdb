# Reel Insights – TMDB Movie Analytics

An end-to-end movie industry data analytics project using:

- Python
- Pandas
- NumPy
- SQL
- Matplotlib
- Seaborn
- Plotly
- Streamlit

## Set up the project environment

1. Open this project folder in VS Code.
2. If `.venv` does not exist yet, create it and install the dependencies:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   ```
3. Select the project's `.venv` interpreter with **Python: Select Interpreter**.

## Run the Streamlit app

From the project root, activate the environment and start the app:

```bash
source .venv/bin/activate
streamlit run app.py
```

The app's navigation includes three pages:

- **Dashboard** — Explore key movie metrics and charts. Filter by genre,
  language, minimum rating, and release year. The Budget vs Revenue chart also
  has a popularity range control that filters its points and adjusts the color
  scale. The page shows the current filter values and provides a reset button.
- **Filters** — Combine genres, a release-year range, minimum rating, and
  language to see how many movies match.
- **Query Explorer** — Choose a predefined SQL analysis, filter by genre and
  release year, and set a result limit. Review the generated SQL and parameters,
  execute the query, inspect the results, and download them as CSV.

The Query Explorer includes analyses for highest-grossing, most-profitable,
highest-rated, most-popular, longest, most-voted, and highest-budget movies;
movies by genre; revenue by release year; and return on investment (ROI).

## Running the notebooks in VS Code

Open a notebook and select the project's `.venv` Python kernel from the
**Select Kernel** menu.

The notebooks find the project `data/` directory from either the workspace root
or the `notebooks/` directory, so their data paths do not depend on VS Code's
notebook working-directory setting.

## Project Objectives

- Clean and analyse TMDB movie data.
- Perform SQL and Pandas analysis.
- Build meaningful data visualizations.
- Develop an interactive Streamlit dashboard.
- Explore predefined, filterable SQL analyses and export query results.

## The Streamlit app

- https://reel-insights-tmdb-78m9yr7vr3ljramsev7vvd.streamlit.app/