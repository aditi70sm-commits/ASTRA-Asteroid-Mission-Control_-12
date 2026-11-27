
import os
import requests
import pandas as pd

from datetime import date, timedelta
from dotenv import load_dotenv


# ==========================================
# 1. LOAD NASA API KEY
# ==========================================

load_dotenv()

API_KEY = os.getenv("NASA_API_KEY")

# NASA NeoWs API endpoint
URL = "https://api.nasa.gov/neo/rest/v1/feed"


# ==========================================
# 2. FETCH ASTEROID DATA (MAX 7 DAYS)
# ==========================================

def get_week(start_date, end_date):

    if not API_KEY:
        raise ValueError(
            "NASA API key not found in .env file"
        )

    print(f"Connecting to NASA: {start_date} to {end_date}")

    response = requests.get(
        URL,
        params={
            "start_date": start_date,
            "end_date": end_date,
            "api_key": API_KEY
        },
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    rows = []

    # Extract asteroid information date by date
    for approach_date, asteroids in data.get(
        "near_earth_objects", {}
    ).items():

        for asteroid in asteroids:

            diameter = asteroid["estimated_diameter"]["meters"]

            approach = asteroid.get(
                "close_approach_data", []
            )

            if not approach:
                continue

            # Find approach information for this date
            ca = next(
                (
                    item for item in approach
                    if item["close_approach_date"] == approach_date
                ),
                approach[0]
            )

            # Diameter calculations
            diameter_min = diameter["estimated_diameter_min"]
            diameter_max = diameter["estimated_diameter_max"]

            diameter_avg = (
                diameter_min + diameter_max
            ) / 2

            diameter_error = (
                diameter_max - diameter_min
            ) / 2

            # Store asteroid information
            rows.append({

                "id": asteroid["id"],

                "name": asteroid["name"],

                "designation": asteroid.get("designation"),

                "date": approach_date,

                "diameter_min_m": diameter_min,

                "diameter_max_m": diameter_max,

                "diameter_avg_m": diameter_avg,

                "diameter_error_m": diameter_error,

                "miss_km": float(
                    ca["miss_distance"]["kilometers"]
                ),

                "speed_kmh": float(
                    ca["relative_velocity"]["kilometers_per_hour"]
                ),

                "hazardous": asteroid[
                    "is_potentially_hazardous_asteroid"
                ]
            })

    # Convert records into DataFrame
    df = pd.DataFrame(rows)

    if not df.empty:

        # Calculate distance in lunar distances
        df["lunar_distances"] = (
            df["miss_km"] / 384400
        )

    return df


# ==========================================
# 3. FETCH DATA FOR ANY DATE RANGE
# ==========================================

def get_date_range(start_date, end_date):

    start = date.fromisoformat(start_date)
    end = date.fromisoformat(end_date)

    if end < start:
        raise ValueError(
            "End date cannot be before start date"
        )

    all_data = []

    current_date = start

    while current_date <= end:

        # NASA API supports a maximum of 7 days
        chunk_end = min(
            current_date + timedelta(days=6),
            end
        )

        print(
            f"\nFetching: {current_date} to {chunk_end}"
        )

        weekly_df = get_week(
            current_date.isoformat(),
            chunk_end.isoformat()
        )

        if not weekly_df.empty:
            all_data.append(weekly_df)

        # Move to the next 7-day period
        current_date = chunk_end + timedelta(days=1)

    # Handle empty results
    if not all_data:
        return pd.DataFrame()

    # Combine all weekly DataFrames
    final_df = pd.concat(
        all_data,
        ignore_index=True
    )

    if not final_df.empty:

        # Remove duplicate asteroid records
        final_df = final_df.drop_duplicates(
            subset=["id", "date"]
        )

        # Sort by estimated asteroid diameter
        final_df = final_df.sort_values(
            "diameter_max_m",
            ascending=False
        ).reset_index(drop=True)

    return final_df


# ==========================================
# 4. TEST NASA API CONNECTION
# ==========================================

if __name__ == "__main__":

    start = date.today()

    end = start + timedelta(days=13)

    print(
        f"\nFetching asteroids from {start} to {end}"
    )

    try:

        df = get_date_range(
            start.isoformat(),
            end.isoformat()
        )

        print("\nNASA CONNECTION SUCCESSFUL!")

        print(
            f"\nTotal asteroid records: {len(df)}"
        )

        if not df.empty:

            print("\nTop 10 largest asteroids:")

            print(
                df.head(10).to_string(index=False)
            )

        else:

            print("\nNo asteroid records found.")

    except requests.exceptions.RequestException as error:

        print("\nNASA API request failed:", error)

    except (ValueError, KeyError) as error:

        print("\nData processing error:", error)
