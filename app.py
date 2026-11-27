
import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import math
import random

from datetime import date, timedelta, datetime
from pathlib import Path

from asteroid_3d import (
    create_3d_view,
    create_animated_3d_view,
    get_asteroid_positions
)

from three_d_scene import render_threejs_scene

from asteroid_data import get_date_range


# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="ASTRA | Asteroid Mission Control",
    page_icon="☄️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# 2. GLOBAL STYLE
# =====================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;600;700;800&family=Rajdhani:wght@400;500;600;700&display=swap');

.stApp {
    background:
    radial-gradient(circle at 50% 0%,
    #14284a 0%,
    #07101f 45%,
    #030712 100%);
    color: #eaf4ff;
}

html, body, [class*="css"] {
    font-family: 'Rajdhani', sans-serif;
}

h1, h2, h3 {
    font-family: 'Orbitron', sans-serif !important;
}

section[data-testid="stSidebar"] {
    background: #071426;
    border-right: 1px solid #163c62;
}

div[data-testid="stMetric"] {
    background: linear-gradient(
        145deg,
        #102a48,
        #09172a
    );
    border: 1px solid #24517b;
    padding: 18px;
    border-radius: 14px;
}

div[data-testid="stMetricLabel"] {
    color: #8db9df;
}

div[data-testid="stMetricValue"] {
    color: #67dcff;
}

.stButton > button {
    background: linear-gradient(90deg,#087cae,#16c6e8);
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: bold;
    width: 100%;
}

.stButton > button:hover {
    box-shadow: 0 0 20px #16c6e8;
    color: white;
}

hr {
    border-color: #244b70;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. SESSION STATE
# =====================================================

defaults = {
    "asteroid_df": None,
    "last_range": None,
    "tracking_figure": None,
    "tracking_name": None,
    "simulator_result": None,
    "selected_asteroid": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =====================================================
# 4. SIDEBAR
# =====================================================

with st.sidebar:

    st.markdown("# ☄️ ASTRA")

    st.caption("ASTEROID MISSION CONTROL")

    st.divider()

    st.markdown("### MISSION NAVIGATION")

    page = st.radio(
    "Select Mission Module",
    [
        "Mission Overview",
        "Asteroid Database",
        "3D Space Visualization",
        "Encounter Simulator",
        "Mission Intelligence",
        "Earth Approach Analysis",
        "Close-Approach Monitoring"
    ]
)

    st.divider()

    st.markdown("### DATA CONFIGURATION")

    today = date.today()

    start_date = st.date_input(
        "Start Date",
        today - timedelta(days=7)
    )

    end_date = st.date_input(
        "End Date",
        today + timedelta(days=7)
    )

    if start_date > end_date:
        st.error("Start date must be before end date.")

    else:

        if st.button("LOAD NASA MISSION DATA"):

            with st.spinner("Connecting to NASA NeoWs..."):

                try:

                    df = get_date_range(
                        start_date.isoformat(),
                        end_date.isoformat()
                    )

                    if df is None or df.empty:
                        st.warning("No asteroid data available.")

                    else:

                        st.session_state.asteroid_df = df

                        st.session_state.last_range = (
                            start_date,
                            end_date
                        )

                        st.session_state.tracking_figure = None
                        st.session_state.tracking_name = None

                        st.success("Mission data loaded!")

                except Exception as e:
                    st.error(f"Data loading error: {e}")

    st.divider()

    st.caption("NASA NeoWs + JPL Horizons")

    st.caption("ASTRA SYSTEM VERSION 2.0")


# =====================================================
# 5. HERO HEADER
# =====================================================

st.markdown("""
<div style="
text-align:center;
padding:25px 10px 30px 10px;
">

<h1 style="
font-size:48px;
color:#67dcff;
letter-spacing:7px;
text-shadow:0 0 25px #168acb;
">
☄️ ASTRA
</h1>

<h3 style="
color:#ffffff;
letter-spacing:5px;
">
ASTEROID MISSION CONTROL
</h3>

<p style="
color:#8eb9df;
font-size:18px;
">
NEXT GENERATION NEAR-EARTH OBJECT MONITORING SYSTEM
</p>

</div>
""", unsafe_allow_html=True)



# =====================================================
# 6. DATA VALIDATION
# =====================================================

df = st.session_state.asteroid_df

if df is not None and not df.empty:

    df = df.copy()

    # Calculate average asteroid diameter
    if (
        "diameter_min_m" in df.columns
        and "diameter_max_m" in df.columns
    ):

        df["diameter_avg_m"] = (
            pd.to_numeric(
                df["diameter_min_m"],
                errors="coerce"
            ) +
            pd.to_numeric(
                df["diameter_max_m"],
                errors="coerce"
            )
        ) / 2

    # Standardize velocity column
    if "speed_kmh" in df.columns:
        df["velocity_kmph"] = pd.to_numeric(
            df["speed_kmh"],
            errors="coerce"
        )

    if "name" not in df.columns:
        df["name"] = "Unknown Asteroid"

else:
    df = pd.DataFrame()



# =====================================================
# 7. HELPER FUNCTIONS
# =====================================================

def get_column(data, column, default=0):

    if column in data.columns:
        return data[column].fillna(default)

    return pd.Series(
        [default] * len(data),
        index=data.index
    )


def get_average(data, column):

    if column not in data.columns:
        return 0

    return pd.to_numeric(
        data[column],
        errors="coerce"
    ).mean()


def make_chart_layout(fig, title):

    fig.update_layout(
        title=title,
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(5,15,30,0.8)",
        font=dict(
            color="#d8edff",
            family="Rajdhani"
        ),
        title_font=dict(
            size=20,
            color="#67dcff"
        ),
        margin=dict(
            l=20,
            r=20,
            t=60,
            b=30
        )
    )

    return fig


def get_risk_label(distance):

    if distance < 750000:
        return "HIGH ATTENTION"

    elif distance < 5000000:
        return "MODERATE ATTENTION"

    return "LOWER ATTENTION"


# =====================================================
# 8. MISSION OVERVIEW
# =====================================================

if page == "Mission Overview":

    st.markdown("## 🌌 MISSION OVERVIEW")

    st.write(
        "Monitor near-Earth objects, examine asteroid "
        "characteristics and explore their approach data."
    )

    if df.empty:

        st.info(
            "Load NASA mission data using the sidebar "
            "to activate the dashboard."
        )

    else:

        total = len(df)

        avg_distance = get_average(
            df,
            "miss_km"
        )

        avg_diameter = get_average(
            df,
            "diameter_avg_m"
        )

        avg_velocity = get_average(
            df,
            "velocity_kmph"
        )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "ASTEROID RECORDS",
            f"{total:,}"
        )

        c2.metric(
            "AVG DISTANCE",
            f"{avg_distance:,.0f} km"
        )

        c3.metric(
            "AVG DIAMETER",
            f"{avg_diameter:,.1f} m"
        )

        c4.metric(
            "AVG VELOCITY",
            f"{avg_velocity:,.0f} km/h"
        )

        st.divider()

        st.markdown("### 📡 LIVE MISSION DATA")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        left, right = st.columns(2)

        with left:

            if "diameter_avg_m" in df.columns:

                fig = px.histogram(
                    df,
                    x="diameter_avg_m",
                    nbins=20,
                    title="Asteroid Diameter Distribution"
                )

                make_chart_layout(
                    fig,
                    "ASTEROID SIZE DISTRIBUTION"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

        with right:

            if "miss_km" in df.columns:

                fig = px.histogram(
                    df,
                    x="miss_km",
                    nbins=20,
                    title="Earth Approach Distribution"
                )

                make_chart_layout(
                    fig,
                    "EARTH APPROACH DISTANCE"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )


# =====================================================
# 9. ASTEROID DATABASE
# =====================================================

elif page == "Asteroid Database":

    st.markdown("## 🛰️ ASTEROID DATABASE")

    if df.empty:

        st.warning("Load mission data first.")

    else:

        search = st.text_input(
            "Search asteroid by name"
        )

        filtered = df.copy()

        if search:

            filtered = filtered[
                filtered["name"]
                .astype(str)
                .str.contains(
                    search,
                    case=False,
                    na=False
                )
            ]

        st.markdown(
            f"### {len(filtered)} RECORDS FOUND"
        )

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )

        if not filtered.empty:

            selected = st.selectbox(
                "Select an asteroid",
                filtered["name"].astype(str).unique()
            )

            asteroid = filtered[
                filtered["name"].astype(str) == selected
            ].iloc[0]

            st.divider()

            st.markdown("### ASTEROID PROFILE")

            a, b, c = st.columns(3)

            a.metric(
                "Diameter",
                f"{asteroid.get('diameter_avg_m', 0):,.2f} m"
            )

            b.metric(
                "Miss Distance",
                f"{asteroid.get('miss_km', 0):,.0f} km"
            )

            c.metric(
                "Velocity",
                f"{asteroid.get('velocity_kmph', 0):,.0f} km/h"
            )




# =====================================================
# 10. ASTRA | 3D SPACE ENVIRONMENT
# =====================================================

elif page == "3D Space Visualization":

    st.markdown("## ASTRA | 3D SPACE ENVIRONMENT")

    st.markdown(
        "Explore real asteroid trajectories through "
        "an interactive Three.js space environment."
    )

    st.divider()

    if df.empty:

        st.warning("Load asteroid data first.")

    else:

        asteroid_name = st.selectbox(
            "SELECT ASTEROID TARGET",
            df["name"].astype(str).unique(),
            key="astra_3d_target"
        )

        selected = df[
            df["name"].astype(str) == asteroid_name
        ].iloc[0]

        asteroid_id = str(selected["id"]).strip()

        st.markdown("### MISSION TARGET")

        col1, col2 = st.columns(2)

        col1.metric(
            "TARGET",
            asteroid_name
        )

        col2.metric(
            "NASA NEO ID",
            asteroid_id
        )

        st.divider()

        st.markdown("### INTERACTIVE ORBITAL ENVIRONMENT")

        days = st.slider(
            "ORBITAL DATA WINDOW (DAYS)",
            min_value=7,
            max_value=90,
            value=30,
            step=1
        )

        if st.button(
            "INITIALIZE 3D SPACE ENVIRONMENT",
            use_container_width=True
        ):

            try:

                with st.spinner(
                    "Connecting to JPL Horizons..."
                ):

                    positions = get_asteroid_positions(
                        asteroid_id,
                        days=days
                    )

                    st.session_state["astra_3d_positions"] = positions

                    st.session_state["astra_3d_loaded_target"] = asteroid_name

                st.success(
                    "JPL orbital data successfully retrieved."
                )

            except Exception as e:

                st.error(
                    f"JPL data retrieval failed: {e}"
                )

        if (
            "astra_3d_positions" in st.session_state
            and st.session_state.get("astra_3d_loaded_target") == asteroid_name
        ):

            positions = st.session_state["astra_3d_positions"]

            st.markdown(
                "### ASTRA THREE.JS MISSION VIEW"
            )

            st.caption(
                "Real JPL coordinates | Interactive camera | "
                "Asteroid trajectory timeline"
            )

            render_threejs_scene(positions)

            st.divider()

            st.markdown("### ORBITAL DATA SUMMARY")

            closest_index = positions["distance_km"].idxmin()

            closest = positions.loc[closest_index]

            a, b, c = st.columns(3)

            a.metric(
                "JPL DATA POINTS",
                len(positions)
            )

            b.metric(
                "CLOSEST SAMPLED DISTANCE",
                f"{closest['distance_km']:,.0f} km"
            )

            c.metric(
                "CLOSEST SAMPLE DATE",
                str(closest["date"])
            )

            with st.expander("VIEW RAW JPL POSITION DATA"):

                st.dataframe(
                    positions,
                    use_container_width=True
                )
# 11. CINEMATIC ENCOUNTER SIMULATOR
# =====================================================

elif page == "Encounter Simulator":

    st.markdown("## 🚀 CINEMATIC ENCOUNTER SIMULATOR")

    st.write(
        "Explore hypothetical asteroid encounter scenarios "
        "using adjustable visualization parameters."
    )

    st.info(
        "This is an educational scenario simulator, "
        "not a real-time impact prediction system."
    )

    st.markdown("### MISSION PARAMETERS")

    col1, col2 = st.columns(2)

    with col1:

        diameter = st.slider(
            "Asteroid Diameter (meters)",
            1,
            2000,
            250
        )

        velocity = st.slider(
            "Relative Velocity (km/s)",
            1.0,
            70.0,
            20.0
        )

    with col2:

        distance = st.slider(
            "Hypothetical Distance (km)",
            10000,
            10000000,
            500000,
            step=10000
        )

        density = st.slider(
            "Asteroid Density (kg/m³)",
            1000,
            8000,
            3000
        )

    if st.button("INITIATE ENCOUNTER SIMULATION"):

        radius = diameter / 2

        volume = (4 / 3) * math.pi * radius ** 3

        mass = volume * density

        velocity_ms = velocity * 1000

        energy_joules = (
            0.5 * mass * velocity_ms ** 2
        )

        energy_mt = energy_joules / 4.184e15

        st.session_state.simulator_result = {
            "diameter": diameter,
            "velocity": velocity,
            "distance": distance,
            "mass": mass,
            "energy": energy_mt
        }

    result = st.session_state.simulator_result

    if result:

        st.divider()

        st.markdown("### 🌌 SIMULATION RESULTS")

        a, b, c = st.columns(3)

        a.metric(
            "ASTEROID MASS",
            f"{result['mass']:,.2e} kg"
        )

        b.metric(
            "RELATIVE VELOCITY",
            f"{result['velocity']} km/s"
        )

        c.metric(
            "DISTANCE",
            f"{result['distance']:,} km"
        )

        st.markdown("### ENERGY ESTIMATE")

        st.metric(
            "Kinetic Energy Equivalent",
            f"{result['energy']:,.4f} megatons TNT"
        )

        st.caption(
            "The energy estimate assumes a spherical object "
            "and constant density. It is a theoretical "
            "kinetic-energy calculation, not an impact forecast."
        )

        st.markdown("### ORBITAL ENCOUNTER VISUALIZATION")

        theta = list(range(361))

        earth_x = [
            math.cos(math.radians(x))
            for x in theta
        ]

        earth_y = [
            math.sin(math.radians(x))
            for x in theta
        ]

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=earth_x,
                y=earth_y,
                mode="lines",
                name="Earth Orbit",
                line=dict(
                    color="#36baff",
                    width=3
                )
            )
        )

        fig.add_trace(
            go.Scatter(
                x=[-1.8, 1.8],
                y=[0.4, 0.4],
                mode="lines+markers",
                name="Illustrative Asteroid Path",
                line=dict(
                    color="#ff9b48",
                    width=3,
                    dash="dash"
                ),
                marker=dict(size=10)
            )
        )

        fig.add_trace(
            go.Scatter(
                x=[0],
                y=[0],
                mode="markers",
                name="Earth",
                marker=dict(
                    size=28,
                    color="#168cff"
                )
            )
        )

        fig.update_layout(
            template="plotly_dark",
            title="ILLUSTRATIVE ENCOUNTER SCENARIO",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=500,
            xaxis=dict(
                visible=False,
                scaleanchor="y"
            ),
            yaxis=dict(
                visible=False
            )
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


# =====================================================
# 12. ASTRA MISSION INTELLIGENCE
# =====================================================

elif page == "Mission Intelligence":

    st.markdown("## 🧠 ASTRA MISSION INTELLIGENCE")

    st.write(
        "A data-driven summary of the loaded asteroid records."
    )

    if df.empty:

        st.warning("Load NASA data first.")

    else:

        avg_distance = get_average(
            df,
            "miss_km"
        )

        avg_velocity = get_average(
            df,
            "velocity_kmph"
        )

        avg_diameter = get_average(
            df,
            "diameter_avg_m"
        )

        closest = df.loc[
            pd.to_numeric(
                df["miss_km"],
                errors="coerce"
            ).idxmin()
        ]

        largest = df.loc[
            pd.to_numeric(
                df["diameter_avg_m"],
                errors="coerce"
            ).idxmax()
        ]

        fastest = df.loc[
            pd.to_numeric(
                df["velocity_kmph"],
                errors="coerce"
            ).idxmax()
        ]

        st.markdown("### MISSION HIGHLIGHTS")

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "CLOSEST APPROACH",
            str(closest["name"])
        )

        c2.metric(
            "LARGEST ASTEROID",
            str(largest["name"])
        )

        c3.metric(
            "FASTEST ASTEROID",
            str(fastest["name"])
        )

        st.divider()

        st.markdown("### 🔍 AUTOMATED DATA OBSERVATIONS")

        if avg_distance < 5000000:

            st.warning(
                "The average recorded miss distance is "
                "below 5 million km. Review individual "
                "approach records for further analysis."
            )

        else:

            st.success(
                "The average recorded miss distance "
                "is above 5 million km."
            )

        st.info(
            f"Average asteroid diameter: "
            f"{avg_diameter:,.2f} meters."
        )

        st.info(
            f"Average recorded velocity: "
            f"{avg_velocity:,.2f} km/h."
        )

        st.caption(
            "These observations describe the selected dataset. "
            "They do not establish an asteroid's impact risk."
        )



# =====================================================
# 13. EARTH APPROACH ANALYSIS
# =====================================================

elif page == "Earth Approach Analysis":

    st.markdown("## 🌍 EARTH APPROACH ANALYSIS")

    if df.empty:

        st.warning("Load asteroid data first.")

    else:

        # Ensure numeric values
        analysis_df = df.copy()

        analysis_df["miss_km"] = pd.to_numeric(
            analysis_df["miss_km"],
            errors="coerce"
        )

        analysis_df["diameter_avg_m"] = (
            pd.to_numeric(
                analysis_df["diameter_min_m"],
                errors="coerce"
            ) +
            pd.to_numeric(
                analysis_df["diameter_max_m"],
                errors="coerce"
            )
        ) / 2

        analysis_df["speed_kmh"] = pd.to_numeric(
            analysis_df["speed_kmh"],
            errors="coerce"
        )

        # -----------------------------------------
        # DISTANCE VS DIAMETER
        # -----------------------------------------

        st.markdown("### 📊 DISTANCE VS DIAMETER")

        fig_scatter = px.scatter(
            analysis_df.dropna(
                subset=[
                    "miss_km",
                    "diameter_avg_m"
                ]
            ),
            x="miss_km",
            y="diameter_avg_m",
            hover_name="name",
            color="hazardous",
            size="diameter_avg_m",
            title="Asteroid Distance vs Diameter",
            labels={
                "miss_km": "Miss Distance (km)",
                "diameter_avg_m": "Average Diameter (m)",
                "hazardous": "Potentially Hazardous"
            }
        )

        fig_scatter.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(5,15,30,0.8)",
            height=550
        )

        st.plotly_chart(
            fig_scatter,
            use_container_width=True
        )

        st.divider()

        # -----------------------------------------
        # VELOCITY ANALYSIS
        # -----------------------------------------

        st.markdown("### 🚀 ASTEROID VELOCITY ANALYSIS")

        fig_velocity = px.bar(
            analysis_df,
            x="name",
            y="speed_kmh",
            color="hazardous",
            title="Asteroid Relative Velocity",
            labels={
                "name": "Asteroid",
                "speed_kmh": "Velocity (km/h)"
            }
        )

        fig_velocity.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(5,15,30,0.8)",
            height=500
        )

        st.plotly_chart(
            fig_velocity,
            use_container_width=True
        )

        st.divider()

        # -----------------------------------------
        # CLOSEST APPROACH RECORDS
        # -----------------------------------------

        st.markdown("### 🌍 CLOSEST EARTH APPROACHES")

        closest_records = analysis_df.sort_values(
            "miss_km",
            ascending=True
        ).head(10)

        st.dataframe(
            closest_records,
            use_container_width=True,
            hide_index=True
        )


# =====================================================
# 14. CLOSE-APPROACH MONITORING SYSTEM
# =====================================================

elif page == "Close-Approach Monitoring":

    st.markdown("## 🌍 CLOSE-APPROACH MONITORING SYSTEM")

    st.write(
        "Monitor near-Earth asteroid approaches, "
        "compare distances and examine potentially "
        "hazardous objects in the selected dataset."
    )

    if df.empty:

        st.warning("Load NASA asteroid data first.")

    else:

        monitor_df = df.copy()

        # -----------------------------------------
        # DATA PREPARATION
        # -----------------------------------------

        monitor_df["miss_km"] = pd.to_numeric(
            monitor_df["miss_km"],
            errors="coerce"
        )

        monitor_df["speed_kmh"] = pd.to_numeric(
            monitor_df["speed_kmh"],
            errors="coerce"
        )

        monitor_df["diameter_min_m"] = pd.to_numeric(
            monitor_df["diameter_min_m"],
            errors="coerce"
        )

        monitor_df["diameter_max_m"] = pd.to_numeric(
            monitor_df["diameter_max_m"],
            errors="coerce"
        )

        monitor_df["diameter_avg_m"] = (
            monitor_df["diameter_min_m"] +
            monitor_df["diameter_max_m"]
        ) / 2

        monitor_df = monitor_df.dropna(
            subset=["miss_km"]
        )

        # -----------------------------------------
        # MONITORING FILTERS
        # -----------------------------------------

        st.markdown("### 🎛️ MONITORING CONTROLS")

        max_distance = st.slider(
            "Maximum Earth Miss Distance (million km)",
            min_value=0.1,
            max_value=100.0,
            value=20.0,
            step=0.5
        )

        hazard_filter = st.selectbox(
            "Hazard Classification",
            [
                "All Asteroids",
                "Potentially Hazardous",
                "Non-Hazardous"
            ]
        )

        # -----------------------------------------
        # APPLY FILTERS
        # -----------------------------------------

        filtered_df = monitor_df[
            monitor_df["miss_km"] <= max_distance * 1000000
        ].copy()

        if hazard_filter == "Potentially Hazardous":

            filtered_df = filtered_df[
                filtered_df["hazardous"] == True
            ]

        elif hazard_filter == "Non-Hazardous":

            filtered_df = filtered_df[
                filtered_df["hazardous"] == False
            ]

        # -----------------------------------------
        # MISSION STATISTICS
        # -----------------------------------------

        st.divider()

        st.markdown("### 📡 MONITORING STATISTICS")

        total = len(filtered_df)

        hazardous_count = (
            filtered_df["hazardous"]
            .eq(True)
            .sum()
        )

        closest_distance = (
            filtered_df["miss_km"].min()
            if total > 0 else 0
        )

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "MONITORED OBJECTS",
            f"{total:,}"
        )

        c2.metric(
            "POTENTIALLY HAZARDOUS",
            f"{hazardous_count:,}"
        )

        c3.metric(
            "CLOSEST MISS DISTANCE",
            f"{closest_distance:,.0f} km"
        )

        st.divider()

        # -----------------------------------------
        # CLOSEST APPROACH RANKING
        # -----------------------------------------

        st.markdown("### 🏆 CLOSEST ASTEROID APPROACHES")

        if filtered_df.empty:

            st.info(
                "No asteroid records match the selected filters."
            )

        else:

            closest_objects = filtered_df.sort_values(
                "miss_km",
                ascending=True
            ).head(10)

            st.dataframe(
                closest_objects[
                    [
                        "name",
                        "designation",
                        "date",
                        "miss_km",
                        "diameter_avg_m",
                        "speed_kmh",
                        "hazardous"
                    ]
                ],
                use_container_width=True,
                hide_index=True
            )

            st.divider()

            # -----------------------------------------
            # DISTANCE VISUALIZATION
            # -----------------------------------------

            st.markdown("### 📊 EARTH DISTANCE COMPARISON")

            fig_distance = px.bar(
                closest_objects,
                x="name",
                y="miss_km",
                color="hazardous",
                hover_data=[
                    "diameter_avg_m",
                    "speed_kmh",
                    "date"
                ],
                title="10 Closest Recorded Approaches",
                labels={
                    "name": "Asteroid",
                    "miss_km": "Miss Distance (km)",
                    "hazardous": "Potentially Hazardous"
                }
            )

            fig_distance.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(5,15,30,0.8)",
                height=500
            )

            st.plotly_chart(
                fig_distance,
                use_container_width=True
            )

            st.divider()

            # -----------------------------------------
            # DIAMETER VS VELOCITY
            # -----------------------------------------

            st.markdown("### 🚀 SIZE VS VELOCITY")

            fig_size = px.scatter(
                filtered_df,
                x="diameter_avg_m",
                y="speed_kmh",
                color="hazardous",
                hover_name="name",
                size="diameter_avg_m",
                title="Asteroid Size and Velocity",
                labels={
                    "diameter_avg_m": "Average Diameter (m)",
                    "speed_kmh": "Velocity (km/h)",
                    "hazardous": "Potentially Hazardous"
                }
            )

            fig_size.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(5,15,30,0.8)",
                height=500
            )

            st.plotly_chart(
                fig_size,
                use_container_width=True
            )

            # -----------------------------------------
            # ASTEROID DETAIL
            # -----------------------------------------

            st.divider()

            st.markdown("### 🔎 INDIVIDUAL ASTEROID MONITOR")

            selected_name = st.selectbox(
                "Select asteroid for detailed monitoring",
                filtered_df["name"].astype(str).unique()
            )

            selected_asteroid = filtered_df[
                filtered_df["name"].astype(str) == selected_name
            ].iloc[0]

            a, b, c = st.columns(3)

            a.metric(
                "MISS DISTANCE",
                f"{selected_asteroid['miss_km']:,.0f} km"
            )

            b.metric(
                "DIAMETER",
                f"{selected_asteroid['diameter_avg_m']:,.2f} m"
            )

            c.metric(
                "VELOCITY",
                f"{selected_asteroid['speed_kmh']:,.0f} km/h"
            )

            st.write(
                "**Designation:**",
                selected_asteroid["designation"]
            )

            st.write(
                "**Approach date:**",
                selected_asteroid["date"]
            )

            st.write(
                "**Potentially hazardous classification:**",
                selected_asteroid["hazardous"]
            )

            st.caption(
                "Monitoring is based on the loaded NASA dataset. "
                "Potentially hazardous classification does not "
                "mean an asteroid is predicted to impact Earth."
            )
# =====================================================
# 14. FOOTER
# =====================================================

st.divider()

st.markdown("""
<div style="
    text-align:center;
    padding:25px;
    color:#7594B8;
">

<h3 style="
    color:#68D9FF;
    letter-spacing:4px;
">
✦ ASTRA | ASTEROID MISSION CONTROL
</h3>

<p>
Powered by NASA NeoWs API and JPL Horizons
</p>

<p style="
    font-size:13px;
">
Exploring Near-Earth Objects Through Data, Science and Visualization
</p>

<p style="
    font-size:11px;
    color:#536d8a;
">
Educational and research visualization.
Not an official NASA operational warning system.
</p>

</div>
""", unsafe_allow_html=True)
