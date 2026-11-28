
import streamlit as st


# Application configuration
st.set_page_config(
    page_title="Reel Insights - TMDB",
    page_icon="🎬",
    layout="wide"
)


# Define application pages
pages = [
    st.Page(
        "pages/1_Dashboard.py",
        title="Dashboard",
        icon=":material/dashboard:",
        default=True
    ),

    st.Page(
        "pages/2_Filters.py",
        title="Filters",
        icon=":material/filter_list:"
    ),

    st.Page(
        "pages/3_Query_Explorer.py",
        title="Query Explorer",
        icon=":material/database:"
    )
]


# Sidebar navigation
navigation = st.navigation(pages)

# Run selected page
navigation.run()
