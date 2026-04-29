import logging

import pandas as pd
import streamlit as st

from data.brickset_client import fetch_sets
from scoring.scoring_model import calculate_investment_score, recommendation

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

st.set_page_config(page_title="LEGO Investment Dashboard", layout="wide")


@st.cache_data(ttl=3600)
def load_data():
    try:
        df = fetch_sets()
        if df.empty:
            st.error("No data available. Please check your BRICKSET_API_KEY and internet connection.")
            return pd.DataFrame()
        df["investment_score"] = df.apply(calculate_investment_score, axis=1)
        df["recommendation"] = df["investment_score"].apply(recommendation)
        logger.info(f"Loaded {len(df)} sets successfully")
        return df
    except Exception as e:
        logger.error(f"Error loading data: {e}")
        st.error(f"Failed to load data: {str(e)}")
        return pd.DataFrame()


def apply_filters(df: pd.DataFrame) -> pd.DataFrame:
    st.sidebar.header("Filters")

    themes = ["All"] + sorted(df["theme"].dropna().unique().tolist())
    selected_theme = st.sidebar.selectbox("Theme", themes)

    retiring_options = sorted(df["retiring_flag"].unique().tolist())
    selected_retiring = st.sidebar.multiselect(
        "Retiring Status",
        options=retiring_options,
        default=retiring_options,
    )

    selected_recommendations = st.sidebar.multiselect(
        "Recommendation",
        options=sorted(df["recommendation"].unique().tolist()),
        default=sorted(df["recommendation"].unique().tolist()),
    )

    min_score = int(df["investment_score"].min())
    max_score = int(df["investment_score"].max())
    selected_score = st.sidebar.slider(
        "Minimum Investment Score",
        min_value=min_score,
        max_value=max_score,
        value=min_score,
    )

    min_wanted = int(df["wanted_by"].min())
    max_wanted = int(df["wanted_by"].max())
    selected_wanted = st.sidebar.slider(
        "Minimum Wanted By",
        min_value=min_wanted,
        max_value=max_wanted,
        value=min_wanted,
        step=100,
    )

    filtered_df = df.copy()

    if selected_theme != "All":
        filtered_df = filtered_df[filtered_df["theme"] == selected_theme]

    filtered_df = filtered_df[filtered_df["retiring_flag"].isin(selected_retiring)]
    filtered_df = filtered_df[filtered_df["recommendation"].isin(selected_recommendations)]
    filtered_df = filtered_df[filtered_df["investment_score"] >= selected_score]
    filtered_df = filtered_df[filtered_df["wanted_by"] >= selected_wanted]

    return filtered_df


def build_summary_metrics(df: pd.DataFrame) -> None:
    total_sets = len(df)
    buy_count = int((df["recommendation"] == "Buy").sum())
    wait_count = int((df["recommendation"] == "Wait").sum())
    skip_count = int((df["recommendation"] == "Skip").sum())
    avg_score = round(df["investment_score"].mean(), 1) if total_sets else 0
    avg_price = round(df["retail_price"].mean(), 2) if total_sets else 0

    col1, col2, col3, col4, col5, col6 = st.columns(6)
    col1.metric("Total Sets", total_sets)
    col2.metric("Buy", buy_count)
    col3.metric("Wait", wait_count)
    col4.metric("Skip", skip_count)
    col5.metric("Avg Score", avg_score)
    col6.metric("Avg Retail Price", f"${avg_price}")


def build_top_buys(df: pd.DataFrame) -> None:
    st.subheader("Top Sets to Buy")

    top_buys = (
        df[df["recommendation"] == "Buy"]
        .sort_values(by="investment_score", ascending=False)
        .head(10)
    )

    if top_buys.empty:
        st.info("No Buy recommendations match the current filters.")
        return

    st.dataframe(
        top_buys[["set_number", "name", "theme", "retail_price", "pieces", "minifigs", "wanted_by", "retiring_flag", "investment_score", "recommendation"]],
        width="stretch",
        hide_index=True,
    )


def build_full_table(df: pd.DataFrame) -> None:
    st.subheader("All Scored Sets")

    display_df = df.sort_values(by="investment_score", ascending=False).copy()
    st.dataframe(
        display_df[["set_number", "name", "theme", "release_year", "retail_price", "pieces", "minifigs", "wanted_by", "retiring_flag", "investment_score", "recommendation"]],
        width="stretch",
        hide_index=True,
    )


def build_theme_chart(df: pd.DataFrame) -> None:
    st.subheader("Average Score by Theme")

    theme_scores = (
        df.groupby("theme", as_index=False)["investment_score"]
        .mean()
        .sort_values(by="investment_score", ascending=False)
    )

    if theme_scores.empty:
        st.info("No theme data available for the current filters.")
        return

    st.bar_chart(theme_scores.set_index("theme"))


def build_recommendation_chart(df: pd.DataFrame) -> None:
    st.subheader("Recommendation Mix")

    recommendation_counts = (
        df["recommendation"].value_counts().rename_axis("recommendation").reset_index(name="count")
    )

    if recommendation_counts.empty:
        st.info("No recommendations available for the current filters.")
        return

    st.bar_chart(recommendation_counts.set_index("recommendation"))


def build_price_chart(df: pd.DataFrame) -> None:
    st.subheader("Price Range by Recommendation")

    if df.empty:
        st.info("No price data available for the current filters.")
        return

    price_data = (
        df.groupby("recommendation")["retail_price"]
        .agg(["mean", "min", "max"])
        .round(2)
    )
    st.bar_chart(price_data["mean"])


def main() -> None:
    st.title("LEGO Investment Dashboard")
    st.write("Track sets, compare opportunities, and identify which sets look strongest based on the current scoring model.")

    df = load_data()
    filtered_df = apply_filters(df)

    build_summary_metrics(filtered_df)

    left_col, right_col = st.columns(2)
    with left_col:
        build_top_buys(filtered_df)
        build_theme_chart(filtered_df)

    with right_col:
        build_recommendation_chart(filtered_df)
        build_price_chart(filtered_df)

    build_full_table(filtered_df)


if __name__ == "__main__":
    main()
