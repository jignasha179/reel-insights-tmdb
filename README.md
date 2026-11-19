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

## Running the notebooks in VS Code

1. Open this project folder in VS Code.
2. Select the project's `.venv` interpreter with **Python: Select Interpreter**.
   If it does not exist yet, create it in the project folder and install the
   dependencies:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   ```

3. Open a notebook and select the `.venv` Python kernel from the **Select Kernel**
   menu.

The notebooks find the project `data/` directory from either the workspace root
or the `notebooks/` directory, so their data paths do not depend on VS Code's
notebook working-directory setting.

## Project Objectives

- Clean and analyse TMDB movie data.
- Perform SQL and Pandas analysis.
- Build meaningful data visualizations.
- Develop an interactive Streamlit dashboard.
