\# 🚀 ASTRA — Asteroid Mission Control



\### Tracking Asteroids. Understanding Our Cosmic Neighbourhood.



ASTRA is an interactive asteroid tracking and orbital analysis platform designed to explore, visualize and understand Near-Earth Objects (NEOs).



Powered by NASA's NeoWs API and JPL Horizons data, ASTRA brings asteroid tracking, orbital information, close-approach analysis and interactive 3D visualization into a unified mission-control experience.



\---



\## 🌌 Mission



To make asteroid observation and orbital analysis more accessible through an interactive, data-driven space exploration platform.



\## ✨ Core Features



\- \*\*Asteroid Tracking:\*\* Explore Near-Earth Asteroids using NASA data.

\- \*\*Date Range Analysis:\*\* Retrieve and analyze asteroid observations across selected date ranges.

\- \*\*3D Visualization:\*\* Explore asteroid representations and spatial visualizations.

\- \*\*Orbital Analysis:\*\* Examine asteroid trajectory and orbital information.

\- \*\*Earth Approach Analysis:\*\* Investigate asteroid close approaches and miss distances.

\- \*\*Asteroid Comparison:\*\* Analyze asteroid characteristics such as estimated diameter and velocity.

\- \*\*Encounter Simulation:\*\* Explore asteroid encounter scenarios through an interactive simulator.



\## 🛰️ Data Sources



\- NASA Near Earth Object Web Service (NeoWs)

\- NASA/JPL Horizons System



\## 🛠️ Technology Stack



\- Python

\- Streamlit

\- Plotly

\- Three.js

\- HTML5

\- CSS3

\- JavaScript

\- Pandas

\- NASA APIs



\## 📁 Project Structure



```text

ASTEROID-TRACKER/

│

├── app.py

├── asteroid\_data.py

├── asteroid\_3d.py

├── three\_d\_scene.py

├── style.css

├── requirements.txt

│

├── simulator/

│   ├── encounter.html

│   ├── encounter.css

│   └── encounter.js

│

├── .gitignore

└── README.md

```



\## ⚙️ Installation and Setup



\### 1. Clone the repository



```bash

git clone https://github.com/aditi70sm-commits/ASTRA-Asteroid-Mission-Control\_-12.git

```



\### 2. Enter the project directory



```bash

cd ASTRA-Asteroid-Mission-Control\_-12

```



\### 3. Create a virtual environment



```bash

py -m venv venv

```



\### 4. Activate the environment (Windows PowerShell)



```powershell

.\\venv\\Scripts\\Activate.ps1

```



\### 5. Install dependencies



```bash

pip install -r requirements.txt

```



\### 6. Configure NASA API credentials



Create a `.env` file in the project directory:



```env

NASA\_API\_KEY=your\_nasa\_api\_key

```



Get an API key from https://api.nasa.gov/



\### 7. Launch ASTRA



```bash

streamlit run app.py

```



\## 🏗️ System Architecture



ASTRA follows a modular architecture that separates data acquisition, application logic, visualization and simulation.



```mermaid

flowchart TB



&#x20;   U\["User / Space Researcher"]



&#x20;   subgraph APP\["ASTRA MISSION CONTROL"]

&#x20;       A\["app.py - Streamlit Interface"]

&#x20;   end



&#x20;   subgraph DATA\["DATA ACQUISITION"]

&#x20;       B\["asteroid\_data.py"]

&#x20;       N\["NASA NeoWs API"]

&#x20;       J\["JPL Horizons System"]

&#x20;   end



&#x20;   subgraph VIS\["VISUALIZATION ENGINE"]

&#x20;       C\["asteroid\_3d.py"]

&#x20;       D\["three\_d\_scene.py"]

&#x20;       P\["Plotly / 3D Visualizations"]

&#x20;   end



&#x20;   subgraph SIM\["ENCOUNTER SIMULATOR"]

&#x20;       E\["encounter.html"]

&#x20;       F\["encounter.css"]

&#x20;       G\["encounter.js"]

&#x20;   end



&#x20;   U --> A

&#x20;   A --> B

&#x20;   B <--> N

&#x20;   B <--> J

&#x20;   A --> C

&#x20;   A --> D

&#x20;   C --> P

&#x20;   D --> P

&#x20;   A --> E

&#x20;   E --- F

&#x20;   E --- G

```



\### Architecture Components



| Component | Responsibility |

|---|---|

| app.py | Main application interface |

| asteroid\_data.py | Asteroid data acquisition and processing |

| asteroid\_3d.py | 3D asteroid visualization |

| three\_d\_scene.py | 3D scene generation |

| simulator/ | Interactive encounter simulator |

| NASA NeoWs | Near-Earth Object data |

| JPL Horizons | Astronomical and orbital data |



\*The diagram represents the intended high-level architecture. Individual API and module connections will be validated against the implementation.\*



\## 🔭 Vision



ASTRA aims to evolve into a comprehensive asteroid observation and analysis environment, combining scientific data, interactive visualization and space exploration technologies.



\## 👩‍💻 Project



\*\*ASTRA — Asteroid Mission Control\*\*



Developed by Aditi .



\---



\*Exploring the objects that travel through our cosmic neighbourhood.\*
## 🌌 ASTRA — Platform Preview

Explore the ASTRA mission-control experience through the following platform views.

### 1. Mission Overview
![ASTRA Dashboard](assets/astra-dashboard.png)

### 2. Asteroid Database
![Asteroid Database](assets/asteroid-database.png)

### 3. 3D Space Visualization
![3D Asteroid Visualization](assets/asteroid-3d-visualization.png)

### 4. Encounter Simulator
![Encounter Simulator](assets/encounter-simulator.png)

### 5. Mission Intelligence
![Mission Intelligence](assets/mission-intelligence.png)

### 6. Earth Approach Analysis
![Earth Approach Analysis](assets/earth-approach-analysis.png)

### 7. Close-Approach Monitoring
![Close-Approach Monitoring](assets/close-approach-monitoring.png)
### 6. Earth Approach Analysis
![Earth Approach Analysis](assets/earth-approach-analysis.png)

### 7. Close-Approach Monitoring
![Close-Approach Monitoring](assets/close-approach-monitoring.png)
