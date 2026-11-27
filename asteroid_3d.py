
import requests
import pandas as pd
import plotly.graph_objects as go

from datetime import date, timedelta


# ==========================================
# ASTRA | JPL HORIZONS CONFIGURATION
# ==========================================

HORIZONS_URL = "https://ssd.jpl.nasa.gov/api/horizons.api"

AU_TO_KM = 149597870.7

DARK_SPACE = "#030817"
EARTH_BLUE = "#168BFF"
ASTEROID_ORANGE = "#FF9D32"


# ==========================================
# 1. FETCH REAL JPL POSITION DATA
# ==========================================


def get_asteroid_positions(asteroid_id, days=30):

    today = date.today()

    asteroid_id = str(asteroid_id).strip().strip("()").strip()

    if not asteroid_id:
        raise ValueError("Asteroid ID cannot be empty.")

    if not 1 <= int(days) <= 365:
        raise ValueError("Days must be between 1 and 365.")

    params = {
        "format": "json",
        "COMMAND": f"'DES={asteroid_id};'",
        "OBJ_DATA": "YES",
        "MAKE_EPHEM": "YES",
        "EPHEM_TYPE": "VECTORS",
        "CENTER": "'500@399'",
        "REF_PLANE": "ECLIPTIC",
        "OUT_UNITS": "AU-D",
        "START_TIME": f"'{today.isoformat()}'",
        "STOP_TIME": f"'{(today + timedelta(days=days)).isoformat()}'",
        "STEP_SIZE": "'1 d'",
        "VEC_TABLE": "2",
        "CSV_FORMAT": "YES"
    }

    try:

        response = requests.get(
            HORIZONS_URL,
            params=params,
            timeout=45
        )

        response.raise_for_status()

        data = response.json()

    except requests.exceptions.RequestException as error:

        raise ValueError(
            f"JPL connection failed: {error}"
        )

    if "error" in data:
        raise ValueError(str(data["error"]))

    result = data.get("result", "")

    if "$$SOE" not in result or "$$EOE" not in result:
        raise ValueError(
            f"No JPL position data found: {result[:500]}"
        )

    section = result.split("$$SOE")[1].split("$$EOE")[0]

    rows = []

    for line in section.splitlines():

        parts = [
            part.strip().strip('"')
            for part in line.split(",")
        ]

        if len(parts) < 5:
            continue

        try:

            x = float(parts[2].replace("D", "E"))
            y = float(parts[3].replace("D", "E"))
            z = float(parts[4].replace("D", "E"))

            rows.append({

                "date": parts[1],

                "x": x,
                "y": y,
                "z": z

            })

        except (ValueError, IndexError):
            continue

    if not rows:
        raise ValueError(
            "Unable to parse JPL position data."
        )

    df = pd.DataFrame(rows)

    # Calculate geocentric distance in AU
    df["distance_au"] = (
        df["x"] ** 2 +
        df["y"] ** 2 +
        df["z"] ** 2
    ) ** 0.5

    # Convert AU into kilometres
    df["distance_km"] = (
        df["distance_au"] * AU_TO_KM
    )

    return df


# ==========================================
# 2. CALCULATE CLOSEST SAMPLED APPROACH
# ==========================================

def calculate_closest_approach(positions):

    if positions.empty:
        raise ValueError("No asteroid positions available.")

    index = positions["distance_km"].idxmin()

    closest = positions.loc[index]

    return {

        "date": closest["date"],

        "distance_au": float(
            closest["distance_au"]
        ),

        "distance_km": float(
            closest["distance_km"]
        ),

        "x": float(closest["x"]),

        "y": float(closest["y"]),

        "z": float(closest["z"])

    }


# ==========================================
# 3. CREATE ADVANCED 3D ASTEROID SIMULATOR
# ==========================================

def create_3d_view(asteroid_id, days=30):

    positions = get_asteroid_positions(
        asteroid_id,
        days
    )

    closest = calculate_closest_approach(
        positions
    )

    fig = go.Figure()

    # --------------------------------------
    # EARTH AT GEOCENTRIC ORIGIN
    # --------------------------------------

    fig.add_trace(

        go.Scatter3d(

            x=[0],
            y=[0],
            z=[0],

            mode="markers+text",

            marker=dict(

                size=17,

                color=EARTH_BLUE,

                symbol="circle",

                line=dict(
                    color="#A9E5FF",
                    width=3
                ),

                opacity=1

            ),

            text=["EARTH"],

            textposition="bottom center",

            textfont=dict(
                color="#70CEFF",
                size=14
            ),

            name="Earth (Origin)",

            hovertemplate=(
                "<b>EARTH</b><br>"
                "Geocentric Origin<br>"
                "X: 0 AU<br>"
                "Y: 0 AU<br>"
                "Z: 0 AU"
                "<extra></extra>"
            )

        )

    )

    # --------------------------------------
    # ASTEROID TRAJECTORY
    # --------------------------------------

    fig.add_trace(

        go.Scatter3d(

            x=positions["x"],
            y=positions["y"],
            z=positions["z"],

            mode="lines",

            line=dict(

                color=ASTEROID_ORANGE,

                width=7

            ),

            name="JPL Asteroid Trajectory",

            customdata=positions[
                ["date", "distance_km"]
            ],

            hovertemplate=(

                "<b>ASTEROID TRAJECTORY</b><br>"

                "Date: %{customdata[0]}<br>"

                "Distance: %{customdata[1]:,.0f} km<br>"

                "X: %{x:.6f} AU<br>"

                "Y: %{y:.6f} AU<br>"

                "Z: %{z:.6f} AU"

                "<extra></extra>"

            )

        )

    )

    # --------------------------------------
    # ASTEROID POSITION MARKERS
    # --------------------------------------

    fig.add_trace(

        go.Scatter3d(

            x=positions["x"],
            y=positions["y"],
            z=positions["z"],

            mode="markers",

            marker=dict(

                size=3,

                color=positions["distance_au"],

                colorscale="Turbo",

                showscale=True,

                colorbar=dict(

                    title=dict(
                        text="Distance (AU)",
                        font=dict(color="white")
                    ),

                    tickfont=dict(color="white"),

                    bgcolor="#101C35"

                )

            ),

            customdata=positions[
                ["date", "distance_km"]
            ],

            name="Daily Position Data",

            hovertemplate=(

                "<b>DAILY POSITION</b><br>"

                "Date: %{customdata[0]}<br>"

                "Distance: %{customdata[1]:,.0f} km<br>"

                "X: %{x:.6f} AU<br>"

                "Y: %{y:.6f} AU<br>"

                "Z: %{z:.6f} AU"

                "<extra></extra>"

            )

        )

    )

    # --------------------------------------
    # FIRST SAMPLED ASTEROID POSITION
    # --------------------------------------

    first = positions.iloc[0]

    fig.add_trace(

        go.Scatter3d(

            x=[first["x"]],
            y=[first["y"]],
            z=[first["z"]],

            mode="markers+text",

            marker=dict(

                size=8,

                color="#36E6A0",

                symbol="circle"

            ),

            text=["START"],

            textposition="top center",

            textfont=dict(
                color="#36E6A0",
                size=11
            ),

            name="Starting Position",

            hovertemplate=(
                "<b>STARTING POSITION</b><br>"
                "Date: " + str(first["date"]) +
                "<extra></extra>"
            )

        )

    )

    # --------------------------------------
    # CLOSEST SAMPLED POSITION
    # --------------------------------------

    fig.add_trace(

        go.Scatter3d(

            x=[closest["x"]],
            y=[closest["y"]],
            z=[closest["z"]],

            mode="markers+text",

            marker=dict(

                size=11,

                color="#FF365D",

                symbol="diamond",

                line=dict(
                    color="white",
                    width=2
                )

            ),

            text=["CLOSEST SAMPLE"],

            textposition="top center",

            textfont=dict(
                color="#FF6B85",
                size=12
            ),

            name="Closest Sampled Position",

            hovertemplate=(

                "<b>CLOSEST SAMPLED POSITION</b><br>"

                "Date: " + str(closest["date"]) + "<br>"

                "Distance: " +
                f"{closest['distance_km']:,.0f} km"

                "<extra></extra>"

            )

        )

    )

    # --------------------------------------
    # EARTH TO CLOSEST POSITION REFERENCE
    # --------------------------------------

    fig.add_trace(

        go.Scatter3d(

            x=[0, closest["x"]],
            y=[0, closest["y"]],
            z=[0, closest["z"]],

            mode="lines",

            line=dict(

                color="#5A9CFF",

                width=3,

                dash="dash"

            ),

            name="Earth Distance Reference",

            hoverinfo="skip"

        )

    )

    # --------------------------------------
    # AXIS RANGE
    # --------------------------------------

    max_range = max(

        positions["x"].abs().max(),

        positions["y"].abs().max(),

        positions["z"].abs().max(),

        0.01

    ) * 1.15

    # --------------------------------------
    # FINAL 3D LAYOUT
    # --------------------------------------

    fig.update_layout(

        title=dict(

            text=(

                f"<b>ASTRA | 3D ASTEROID ENCOUNTER</b>"
                f"<br><sup>JPL HORIZONS • {asteroid_id}</sup>"

            ),

            x=0.5,

            font=dict(
                color="#75DFFF",
                size=21
            )

        ),

        template="plotly_dark",

        height=780,

        paper_bgcolor=DARK_SPACE,

        plot_bgcolor=DARK_SPACE,

        font=dict(
            color="#D8E8FF",
            family="Arial"
        ),

        margin=dict(
            l=0,
            r=0,
            t=100,
            b=20
        ),

        legend=dict(

            orientation="h",

            yanchor="bottom",

            y=-0.08,

            xanchor="center",

            x=0.5,

            bgcolor="rgba(10,20,45,0.75)"

        ),

        scene=dict(

            bgcolor=DARK_SPACE,

            xaxis=dict(

                title="X POSITION (AU)",

                range=[-max_range, max_range],

                showbackground=True,

                backgroundcolor="#071329",

                gridcolor="#193451",

                zerolinecolor="#426080"

            ),

            yaxis=dict(

                title="Y POSITION (AU)",

                range=[-max_range, max_range],

                showbackground=True,

                backgroundcolor="#071329",

                gridcolor="#193451",

                zerolinecolor="#426080"

            ),

            zaxis=dict(

                title="Z POSITION (AU)",

                range=[-max_range, max_range],

                showbackground=True,

                backgroundcolor="#071329",

                gridcolor="#193451",

                zerolinecolor="#426080"

            ),

            aspectmode="data",

            camera=dict(

                eye=dict(
                    x=1.7,
                    y=1.7,
                    z=1.25
                )

            )

        )

    )

    fig.update_layout(

        scene_dragmode="orbit",

        hoverlabel=dict(

            bgcolor="#10213D",

            bordercolor="#50CFFF",

            font=dict(
                color="white",
                size=13
            )

        )

    )

    return fig


# ==========================================
# 4. DISTANCE OVER TIME GRAPH
# ==========================================

def create_distance_chart(asteroid_id, days=30):

    positions = get_asteroid_positions(
        asteroid_id,
        days
    )

    closest = calculate_closest_approach(
        positions
    )

    fig = go.Figure()

    # Distance trajectory

    fig.add_trace(

        go.Scatter(

            x=positions["date"],

            y=positions["distance_km"],

            mode="lines+markers",

            line=dict(

                color=ASTEROID_ORANGE,

                width=4

            ),

            marker=dict(

                size=6,

                color="#FFE078"

            ),

            name="Earth-Asteroid Distance",

            hovertemplate=(

                "<b>EARTH DISTANCE</b><br>"

                "Date: %{x}<br>"

                "Distance: %{y:,.0f} km"

                "<extra></extra>"

            )

        )

    )

    # Closest sampled point

    fig.add_trace(

        go.Scatter(

            x=[closest["date"]],

            y=[closest["distance_km"]],

            mode="markers+text",

            marker=dict(

                size=13,

                color="#FF365D",

                symbol="diamond"

            ),

            text=["Closest Sample"],

            textposition="top center",

            name="Closest Sampled Position"

        )

    )

    fig.update_layout(

        title=dict(

            text="EARTH–ASTEROID DISTANCE ANALYSIS",

            x=0.5,

            font=dict(
                color="#75DFFF",
                size=19
            )

        ),

        xaxis_title="DATE",

        yaxis_title="DISTANCE (KM)",

        template="plotly_dark",

        height=500,

        paper_bgcolor=DARK_SPACE,

        plot_bgcolor="#071329",

        font=dict(
            color="white"
        ),

        hovermode="x unified"

    )

    fig.update_xaxes(
        showgrid=True,
        gridcolor="#193451"
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor="#193451"
    )

    return fig

# ==========================================
# 5. ASTRA 3D ASTEROID MOVEMENT ANIMATION
# ==========================================

def create_animated_3d_view(asteroid_id, days=30):

    positions = get_asteroid_positions(
        asteroid_id,
        days
    )

    closest = calculate_closest_approach(
        positions
    )

    fig = go.Figure()

    # 1. Earth marker

    fig.add_trace(
        go.Scatter3d(
            x=[0],
            y=[0],
            z=[0],
            mode="markers+text",
            marker=dict(
                size=16,
                color="#168BFF",
                line=dict(color="white", width=2)
            ),
            text=["EARTH"],
            textposition="bottom center",
            name="Earth"
        )
    )

    # 2. Complete asteroid trajectory

    fig.add_trace(
        go.Scatter3d(
            x=positions["x"],
            y=positions["y"],
            z=positions["z"],
            mode="lines",
            line=dict(
                color="#FF9D32",
                width=4
            ),
            name="Full JPL Trajectory"
        )
    )

    # 3. Moving asteroid marker

    fig.add_trace(
        go.Scatter3d(
            x=[positions.iloc[0]["x"]],
            y=[positions.iloc[0]["y"]],
            z=[positions.iloc[0]["z"]],
            mode="markers",
            marker=dict(
                size=10,
                color="#FF365D",
                symbol="diamond"
            ),
            name="Moving Asteroid"
        )
    )

    # 4. Travelled path

    fig.add_trace(
        go.Scatter3d(
            x=[positions.iloc[0]["x"]],
            y=[positions.iloc[0]["y"]],
            z=[positions.iloc[0]["z"]],
            mode="lines",
            line=dict(
                color="#36E6A0",
                width=6
            ),
            name="Travelled Path"
        )
    )

    # 5. Closest sampled position

    fig.add_trace(
        go.Scatter3d(
            x=[closest["x"]],
            y=[closest["y"]],
            z=[closest["z"]],
            mode="markers",
            marker=dict(
                size=8,
                color="#FFE078",
                symbol="diamond"
            ),
            name="Closest Sampled Position"
        )
    )

    # --------------------------------------
    # CREATE ANIMATION FRAMES
    # --------------------------------------

    frames = []

    for i in range(len(positions)):

        current = positions.iloc[i]

        travelled = positions.iloc[:i + 1]

        frames.append(

            go.Frame(

                name=str(i),

                data=[

                    go.Scatter3d(
                        x=[current["x"]],
                        y=[current["y"]],
                        z=[current["z"]]
                    ),

                    go.Scatter3d(
                        x=travelled["x"],
                        y=travelled["y"],
                        z=travelled["z"]
                    )

                ],

                traces=[2, 3],

                layout=go.Layout(

                    title=dict(
                        text=(
                            f"ASTRA | ASTEROID MOVEMENT<br>"
                            f"<sup>{current['date']} | "
                            f"Distance: "
                            f"{current['distance_km']:,.0f} km"
                            f"</sup>"
                        )
                    )

                )

            )

        )

    fig.frames = frames

    # --------------------------------------
    # ANIMATION SLIDER
    # --------------------------------------

    slider_steps = []

    for i, row in positions.iterrows():

        slider_steps.append(

            dict(

                method="animate",

                label=str(i),

                args=[
                    [str(i)],
                    {
                        "mode": "immediate",
                        "frame": {
                            "duration": 0,
                            "redraw": True
                        },
                        "transition": {
                            "duration": 0
                        }
                    }
                ]

            )

        )

    # --------------------------------------
    # PLAY / PAUSE CONTROLS
    # --------------------------------------

    fig.update_layout(

        title=dict(
            text="ASTRA | 3D ASTEROID MOVEMENT",
            x=0.5,
            font=dict(
                color="#75DFFF",
                size=21
            )
        ),

        template="plotly_dark",

        height=750,

        paper_bgcolor="#030817",

        font=dict(
            color="white"
        ),

        scene=dict(

            bgcolor="#030817",

            xaxis_title="X POSITION (AU)",
            yaxis_title="Y POSITION (AU)",
            zaxis_title="Z POSITION (AU)",

            aspectmode="data"

        ),

        updatemenus=[

            dict(

                type="buttons",

                showactive=False,

                x=0.05,
                y=1.12,

                buttons=[

                    dict(

                        label="▶ PLAY",

                        method="animate",

                        args=[
                            None,
                            {
                                "fromcurrent": True,
                                "frame": {
                                    "duration": 250,
                                    "redraw": True
                                },
                                "transition": {
                                    "duration": 100
                                }
                            }
                        ]

                    ),

                    dict(

                        label="⏸ PAUSE",

                        method="animate",

                        args=[
                            [None],
                            {
                                "mode": "immediate",
                                "frame": {
                                    "duration": 0,
                                    "redraw": False
                                },
                                "transition": {
                                    "duration": 0
                                }
                            }
                        ]

                    )

                ]

            )

        ],

        sliders=[

            dict(

                active=0,

                currentvalue=dict(
                    prefix="JPL Sample: "
                ),

                pad=dict(
                    t=45
                ),

                steps=slider_steps

            )

        ],

        margin=dict(
            l=0,
            r=0,
            t=110,
            b=70
        )

    )

    return fig
