import os
from datetime import datetime, timedelta, timezone

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from weather_service.repository import WeatherRepository

def utcnow():
    return datetime.now(timezone.utc)

def main():
    load_dotenv()
    st.set_page_config(page_title="Weather History", layout="centered")
    st.title("Weather History (MongoDB)")

    mongo_uri = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    db = os.getenv("MONGO_DB", "weather")
    col = os.getenv("MONGO_COLLECTION", "observations")
    repo = WeatherRepository(mongo_uri, db, col)

    city = st.text_input("City", value="London").strip()
    range_opt = st.selectbox("Time range", ["Last 1 hour", "Last 6 hours", "Last 24 hours", "Last 7 days"], index=2)

    now = utcnow()
    if range_opt == "Last 1 hour":
        start = now - timedelta(hours=1)
    elif range_opt == "Last 6 hours":
        start = now - timedelta(hours=6)
    elif range_opt == "Last 24 hours":
        start = now - timedelta(hours=24)
    else:
        start = now - timedelta(days=7)

    if st.button("Load"):
        if not city:
            st.error("City cannot be empty.")
            return

        rows = repo.query_observations(city=city, start=start, end=now)
        if not rows:
            st.warning("No data found for this range. Run the client/poller to build history.")
            return

        df = pd.DataFrame(rows)
        df["fetched_at"] = pd.to_datetime(df["fetched_at"], utc=True)
        df = df.sort_values("fetched_at")

        st.subheader(f"Temperature over time for {city}")
        st.line_chart(df.set_index("fetched_at")[["temperature_c"]])

        st.subheader("Latest observation")
        st.json(df.iloc[-1].to_dict())

        st.subheader("Raw data")
        st.dataframe(df, use_container_width=True)

if __name__ == "__main__":
    main()
