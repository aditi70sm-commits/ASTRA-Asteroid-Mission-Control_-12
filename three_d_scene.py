
import json
import math

import pandas as pd
import streamlit.components.v1 as components


def render_threejs_scene(positions):

    # ==========================================
    # 1. VALIDATE INPUT DATA
    # ==========================================

    if positions is None or positions.empty:
        return

    required_columns = [
        "date",
        "x",
        "y",
        "z",
        "distance_km"
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in positions.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    asteroid_data = positions[
        required_columns
    ].copy()

    for column in [
        "x",
        "y",
        "z",
        "distance_km"
    ]:

        asteroid_data[column] = pd.to_numeric(
            asteroid_data[column],
            errors="coerce"
        )

    asteroid_data = asteroid_data.dropna(
        subset=["x", "y", "z"]
    )

    asteroid_data = asteroid_data[
        asteroid_data[
            ["x", "y", "z"]
        ].apply(
            lambda row: all(
                math.isfinite(value)
                for value in row
            ),
            axis=1
        )
    ]

    if asteroid_data.empty:
        return

    asteroid_data["distance_km"] = (
        asteroid_data["distance_km"].fillna(0)
    )

    asteroid_data["date"] = (
        asteroid_data["date"].astype(str)
    )

    data_json = json.dumps(
        asteroid_data.to_dict(orient="records"),
        allow_nan=False
    ).replace("<", "\\u003c")

    # ==========================================
    # 2. THREE.JS HTML ENVIRONMENT
    # ==========================================

    html_code = r"""
    <!DOCTYPE html>
    <html>

    <head>

        <meta charset="UTF-8">

        <meta name="viewport"
              content="width=device-width, initial-scale=1.0">

        <script type="importmap">
        {
            "imports": {
                "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
                "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
            }
        }
        </script>

        <style>

            * {
                box-sizing: border-box;
            }

            body {
                margin: 0;
                overflow: hidden;
                background: #030817;
                font-family: Arial, sans-serif;
            }

            #space {
                width: 100%;
                height: 700px;
                position: relative;
                overflow: hidden;
            }

            canvas {
                display: block;
            }

            #panel {
                position: absolute;
                top: 15px;
                left: 15px;
                color: white;
                background: rgba(3, 12, 30, 0.88);
                padding: 15px;
                border: 1px solid #168BFF;
                border-radius: 10px;
                z-index: 5;
                min-width: 210px;
                backdrop-filter: blur(10px);
            }

            #panel h3 {
                color: #70CEFF;
                margin: 0 0 12px 0;
                font-size: 16px;
            }

            #status {
                color: #55E6A5;
                font-size: 11px;
                margin-bottom: 10px;
            }

            #distance {
                font-size: 19px;
                color: #FFB45E;
                font-weight: bold;
            }

            #date {
                color: #B8D5F5;
                margin-top: 8px;
                font-size: 12px;
            }

            #note {
                position: absolute;
                right: 15px;
                top: 15px;
                color: #A9C5E8;
                font-size: 11px;
                z-index: 5;
                text-align: right;
            }

            #controls {
                position: absolute;
                bottom: 20px;
                left: 50%;
                transform: translateX(-50%);
                display: flex;
                gap: 12px;
                align-items: center;
                background: rgba(3, 12, 30, 0.93);
                padding: 12px;
                border: 1px solid rgba(22,139,255,0.5);
                border-radius: 12px;
                z-index: 5;
                width: 85%;
                backdrop-filter: blur(10px);
            }

            button {
                background: #087BCE;
                border: none;
                color: white;
                padding: 9px 18px;
                border-radius: 6px;
                cursor: pointer;
                font-weight: bold;
            }

            button:hover {
                background: #16A8FF;
            }

            button:disabled {
                opacity: 0.4;
                cursor: not-allowed;
            }

            input[type="range"] {
                flex: 1;
                min-width: 0;
                accent-color: #16A8FF;
            }

            #counter {
                color: #70CEFF;
                font-size: 12px;
                white-space: nowrap;
            }

            @media(max-width: 600px) {

                #space {
                    height: 600px;
                }

                #panel {
                    top: 10px;
                    left: 10px;
                    padding: 11px;
                    min-width: 175px;
                }

                #panel h3 {
                    font-size: 13px;
                }

                #note {
                    top: 12px;
                    right: 10px;
                    font-size: 9px;
                    max-width: 120px;
                }

                #controls {
                    width: 95%;
                    gap: 6px;
                    padding: 9px;
                }

                button {
                    padding: 8px;
                    font-size: 10px;
                }

                #counter {
                    font-size: 10px;
                }

            }

        </style>

    </head>

    <body>

    <div id="space">

        <div id="panel">

            <h3>✦ ASTRA MISSION CONTROL</h3>

            <div id="status">
                ● TRACKING SYSTEM ACTIVE
            </div>

            <div>EARTH DISTANCE</div>

            <div id="distance">
                INITIALIZING...
            </div>

            <div id="date">
                Loading JPL data...
            </div>

        </div>

        <div id="note">
            INTERACTIVE 3D
            <br><br>
            DRAG TO ROTATE • SCROLL TO ZOOM
        </div>

        <div id="controls">

            <button id="play">▶ PLAY</button>

            <button id="pause">Ⅱ PAUSE</button>

            <input
                type="range"
                id="timeline"
                min="0"
                value="0"
                step="1"
            >

            <span id="counter">1 / 1</span>

        </div>

    </div>

    <script id="astra-data" type="application/json">
        __ASTRA_DATA__
    </script>

    <script type="module">

    import * as THREE from "three";

    import { OrbitControls } from
        "three/addons/controls/OrbitControls.js";


    // ==========================================
    // 3. LOAD REAL JPL DATA
    // ==========================================

    const positions = JSON.parse(
        document.getElementById("astra-data").textContent
    ).map(p => ({
        date: String(p.date),
        x: Number(p.x),
        y: Number(p.y),
        z: Number(p.z),
        distance_km: Number(p.distance_km)
    }));

    if (!positions.length) {
        throw new Error("No asteroid positions available");
    }


    // ==========================================
    // 4. SCENE
    // ==========================================

    const container = document.getElementById("space");

    const scene = new THREE.Scene();

    scene.background = new THREE.Color(0x030817);

    scene.fog = new THREE.FogExp2(
        0x030817,
        0.0012
    );


    // ==========================================
    // 5. CAMERA
    // ==========================================

    const camera = new THREE.PerspectiveCamera(
        45,
        container.clientWidth / container.clientHeight,
        0.1,
        2000
    );

    camera.position.set(15, 12, 18);


    // ==========================================
    // 6. RENDERER
    // ==========================================

    const renderer = new THREE.WebGLRenderer({
        antialias: true
    });

    renderer.setSize(
        container.clientWidth,
        container.clientHeight
    );

    renderer.setPixelRatio(
        Math.min(window.devicePixelRatio, 2)
    );

    renderer.outputColorSpace = THREE.SRGBColorSpace;

    renderer.toneMapping = THREE.ACESFilmicToneMapping;

    renderer.toneMappingExposure = 1.2;

    container.appendChild(renderer.domElement);


    // ==========================================
    // 7. ORBIT CONTROLS
    // ==========================================

    const controls = new OrbitControls(
        camera,
        renderer.domElement
    );

    controls.enableDamping = true;

    controls.dampingFactor = 0.05;

    controls.minDistance = 3;

    controls.maxDistance = 100;


    // ==========================================
    // 8. LIGHTING
    // ==========================================

    scene.add(
        new THREE.AmbientLight(0xffffff, 0.8)
    );

    const sunLight = new THREE.DirectionalLight(
        0xffffff,
        3
    );

    sunLight.position.set(10, 8, 10);

    scene.add(sunLight);


    // ==========================================
    // 9. EARTH
    // ==========================================

    const earthGeometry = new THREE.SphereGeometry(
        1.2,
        96,
        96
    );

    const earthMaterial = new THREE.MeshStandardMaterial({
        color: 0xffffff,
        roughness: 0.85,
        metalness: 0.05
    });

    const earth = new THREE.Mesh(
        earthGeometry,
        earthMaterial
    );

    scene.add(earth);


    // ==========================================
    // 10. EARTH TEXTURE
    // ==========================================

    const textureLoader = new THREE.TextureLoader();

    textureLoader.load(
        "https://threejs.org/examples/textures/planets/earth_atmos_2048.jpg",

        texture => {
            texture.colorSpace = THREE.SRGBColorSpace;
            earthMaterial.map = texture;
            earthMaterial.needsUpdate = true;
        },

        undefined,

        () => {
            console.warn("Earth texture could not be loaded");
        }
    );


    // ==========================================
    // 11. ATMOSPHERE
    // ==========================================

    const atmosphere = new THREE.Mesh(

        new THREE.SphereGeometry(1.27, 96, 96),

        new THREE.MeshBasicMaterial({
            color: 0x168BFF,
            transparent: true,
            opacity: 0.13,
            side: THREE.BackSide
        })

    );

    scene.add(atmosphere);


    // ==========================================
    // 12. ASTEROID POSITION SCALING
    // ==========================================

    const maxDistance = Math.max(
        ...positions.map(p =>
            Math.sqrt(
                p.x * p.x +
                p.y * p.y +
                p.z * p.z
            )
        ),
        0.000001
    );

    const scaleFactor = 12 / maxDistance;


    function convertPosition(p) {

        return new THREE.Vector3(
            p.x * scaleFactor,
            p.z * scaleFactor,
            -p.y * scaleFactor
        );

    }


    // ==========================================
    // 13. TRAJECTORY
    // ==========================================

    const trajectoryGeometry = new THREE.BufferGeometry()
        .setFromPoints(
            positions.map(convertPosition)
        );

    const trajectory = new THREE.Line(

        trajectoryGeometry,

        new THREE.LineBasicMaterial({
            color: 0xFF9D32,
            transparent: true,
            opacity: 0.85
        })

    );

    scene.add(trajectory);


    // ==========================================
    // 14. ASTEROID MODEL
    // ==========================================

    const asteroidGeometry = new THREE.IcosahedronGeometry(
        0.23,
        4
    );

    const vertexPositions =
        asteroidGeometry.attributes.position;

    for (let i = 0; i < vertexPositions.count; i++) {

        const variation = 0.88 + Math.random() * 0.24;

        vertexPositions.setXYZ(
            i,
            vertexPositions.getX(i) * variation,
            vertexPositions.getY(i) * variation,
            vertexPositions.getZ(i) * variation
        );

    }

    asteroidGeometry.computeVertexNormals();

    const asteroid = new THREE.Mesh(

        asteroidGeometry,

        new THREE.MeshStandardMaterial({
            color: 0x987B66,
            roughness: 1,
            metalness: 0
        })

    );

    scene.add(asteroid);


    // ==========================================
    // 15. ASTEROID GLOW
    // ==========================================

    const asteroidGlow = new THREE.Mesh(

        new THREE.SphereGeometry(0.31, 32, 32),

        new THREE.MeshBasicMaterial({
            color: 0xFF9D32,
            transparent: true,
            opacity: 0.13
        })

    );

    scene.add(asteroidGlow);


    // ==========================================
    // 16. STAR FIELD
    // ==========================================

    const starPositions = [];

    for (let i = 0; i < 2500; i++) {

        starPositions.push(
            (Math.random() - 0.5) * 400,
            (Math.random() - 0.5) * 400,
            (Math.random() - 0.5) * 400
        );

    }

    const starGeometry = new THREE.BufferGeometry();

    starGeometry.setAttribute(
        "position",
        new THREE.Float32BufferAttribute(starPositions, 3)
    );

    const stars = new THREE.Points(

        starGeometry,

        new THREE.PointsMaterial({
            color: 0xffffff,
            size: 0.12,
            transparent: true,
            opacity: 0.85
        })

    );

    scene.add(stars);


    // ==========================================
    // 17. TIMELINE
    // ==========================================

    let currentIndex = 0;

    let playing = false;

    let lastUpdate = 0;

    const timeline = document.getElementById("timeline");

    const playButton = document.getElementById("play");

    const pauseButton = document.getElementById("pause");

    const distanceDisplay =
        document.getElementById("distance");

    const dateDisplay =
        document.getElementById("date");

    const counter =
        document.getElementById("counter");

    timeline.max = positions.length - 1;

    if (positions.length === 1) {
        playButton.disabled = true;
        pauseButton.disabled = true;
        timeline.disabled = true;
    }


    // ==========================================
    // 18. UPDATE ASTEROID
    // ==========================================

    function updateAsteroid(index) {

        currentIndex = Math.max(
            0,
            Math.min(
                Math.floor(index),
                positions.length - 1
            )
        );

        const current = positions[currentIndex];

        const point = convertPosition(current);

        asteroid.position.copy(point);

        asteroidGlow.position.copy(point);

        distanceDisplay.textContent =
            current.distance_km.toLocaleString(
                undefined,
                { maximumFractionDigits: 0 }
            ) + " KM";

        dateDisplay.textContent =
            "JPL DATE: " + current.date;

        timeline.value = currentIndex;

        counter.textContent =
            (currentIndex + 1) + " / " + positions.length;

    }


    // ==========================================
    // 19. PLAY / PAUSE
    // ==========================================

    playButton.onclick = () => {

        if (positions.length < 2) return;

        if (currentIndex === positions.length - 1) {
            updateAsteroid(0);
        }

        playing = true;

        lastUpdate = performance.now();

    };


    pauseButton.onclick = () => {

        playing = false;

    };


    timeline.addEventListener("input", event => {

        playing = false;

        updateAsteroid(Number(event.target.value));

    });


    // ==========================================
    // 20. ANIMATION ENGINE
    // ==========================================

    function animate(time) {

        requestAnimationFrame(animate);

        controls.update();

        earth.rotation.y += 0.0008;

        stars.rotation.y += 0.00004;

        asteroid.rotation.y += 0.006;

        asteroid.rotation.x += 0.002;


        if (
            playing &&
            time - lastUpdate > 350
        ) {

            if (currentIndex < positions.length - 1) {

                updateAsteroid(currentIndex + 1);

                lastUpdate = time;

            } else {

                playing = false;

            }

        }

        renderer.render(scene, camera);

    }


    // ==========================================
    // 21. INITIALIZE
    // ==========================================

    updateAsteroid(0);

    animate(0);


    // ==========================================
    // 22. RESPONSIVE SIZE
    // ==========================================

    function resizeScene() {

        const width = container.clientWidth;

        const height = container.clientHeight;

        if (!width || !height) return;

        camera.aspect = width / height;

        camera.updateProjectionMatrix();

        renderer.setSize(width, height);

    }

    window.addEventListener("resize", resizeScene);

    const resizeObserver = new ResizeObserver(resizeScene);

    resizeObserver.observe(container);

    </script>

    </body>
    </html>
    """

    # ==========================================
    # 23. INSERT JPL DATA
    # ==========================================

    html_code = html_code.replace(
        "__ASTRA_DATA__",
        data_json
    )

    components.html(
        html_code,
        height=720,
        scrolling=False
    )
