
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";

// ==========================================
// 1. SCENE SETUP
// ==========================================

const container = document.getElementById("space-container");

if (!container) {
    throw new Error("Space container not found in encounter.html");
}

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x020711);

const camera = new THREE.PerspectiveCamera(
    45,
    window.innerWidth / window.innerHeight,
    0.1,
    1000
);

camera.position.set(0, 2, 12);

const renderer = new THREE.WebGLRenderer({
    antialias: true,
    alpha: false
});

renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.2;

container.appendChild(renderer.domElement);

// ==========================================
// 2. CAMERA CONTROLS
// ==========================================

const controls = new OrbitControls(camera, renderer.domElement);

controls.enableDamping = true;
controls.dampingFactor = 0.05;
controls.minDistance = 5;
controls.maxDistance = 22;
controls.target.set(0, 0, 0);

// ==========================================
// 3. CINEMATIC SPACE LIGHTING
// ==========================================

scene.add(new THREE.AmbientLight(0x7896bb, 1.5));

const sun = new THREE.DirectionalLight(0xffffff, 3.5);

sun.position.set(-8, 5, 8);
scene.add(sun);

const blueLight = new THREE.PointLight(
    0x168bff,
    35,
    25
);

blueLight.position.set(5, 3, 5);
scene.add(blueLight);

// ==========================================
// 4. DEEP SPACE STARFIELD
// ==========================================

const starGeometry = new THREE.BufferGeometry();

const starPositions = [];

for (let i = 0; i < 7000; i++) {

    starPositions.push(
        (Math.random() - 0.5) * 180,
        (Math.random() - 0.5) * 180,
        (Math.random() - 0.5) * 180
    );

}

starGeometry.setAttribute(
    "position",
    new THREE.Float32BufferAttribute(starPositions, 3)
);

const starMaterial = new THREE.PointsMaterial({
    color: 0xffffff,
    size: 0.075,
    transparent: true,
    opacity: 0.85,
    sizeAttenuation: true
});

const stars = new THREE.Points(
    starGeometry,
    starMaterial
);

scene.add(stars);

// ==========================================
// 5. EARTH PLANET
// ==========================================

const earthGroup = new THREE.Group();

scene.add(earthGroup);

const textureLoader = new THREE.TextureLoader();

const earthGeometry = new THREE.SphereGeometry(
    2.5,
    128,
    128
);

const earthTexture = textureLoader.load(
    "https://threejs.org/examples/textures/planets/earth_atmos_2048.jpg",
    () => console.log("Earth texture loaded"),
    undefined,
    () => console.error("Earth texture failed to load")
);

earthTexture.colorSpace = THREE.SRGBColorSpace;

const earthMaterial = new THREE.MeshPhongMaterial({
    map: earthTexture,
    specular: new THREE.Color(0x444444),
    shininess: 22
});

const earth = new THREE.Mesh(
    earthGeometry,
    earthMaterial
);

earthGroup.add(earth);

// ==========================================
// 6. EARTH CLOUD LAYER
// ==========================================

const cloudTexture = textureLoader.load(
    "https://threejs.org/examples/textures/planets/earth_clouds_1024.png",
    () => console.log("Cloud texture loaded"),
    undefined,
    () => console.error("Cloud texture failed to load")
);

const cloudMaterial = new THREE.MeshPhongMaterial({
    map: cloudTexture,
    transparent: true,
    opacity: 0.38,
    depthWrite: false
});

const clouds = new THREE.Mesh(
    new THREE.SphereGeometry(2.535, 128, 128),
    cloudMaterial
);

earthGroup.add(clouds);

// ==========================================
// 7. BLUE EARTH ATMOSPHERE
// ==========================================

const atmosphereMaterial = new THREE.MeshBasicMaterial({
    color: 0x168bff,
    transparent: true,
    opacity: 0.20,
    side: THREE.BackSide,
    depthWrite: false
});

const atmosphere = new THREE.Mesh(
    new THREE.SphereGeometry(2.68, 128, 128),
    atmosphereMaterial
);

earthGroup.add(atmosphere);

// ==========================================
// 8. OUTER ATMOSPHERIC GLOW
// ==========================================

const glowMaterial = new THREE.ShaderMaterial({

    uniforms: {},

    vertexShader: `
        varying vec3 vNormal;
        varying vec3 vPosition;

        void main() {
            vNormal = normalize(normalMatrix * normal);

            vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);

            vPosition = -mvPosition.xyz;

            gl_Position = projectionMatrix * mvPosition;
        }
    `,

    fragmentShader: `
        varying vec3 vNormal;
        varying vec3 vPosition;

        void main() {

            float intensity = pow(
                0.75 - dot(
                    normalize(vNormal),
                    normalize(vPosition)
                ),
                3.0
            );

            gl_FragColor = vec4(
                0.12,
                0.48,
                1.0,
                intensity * 0.75
            );

        }
    `,

    blending: THREE.AdditiveBlending,
    side: THREE.BackSide,
    transparent: true,
    depthWrite: false
});

const outerGlow = new THREE.Mesh(
    new THREE.SphereGeometry(2.85, 128, 128),
    glowMaterial
);

earthGroup.add(outerGlow);

// ==========================================
// 9. ASTEROID MODEL
// ==========================================

const asteroidGeometry = new THREE.IcosahedronGeometry(
    0.48,
    4
);

// Create natural-looking surface irregularities

const vertexPositions = asteroidGeometry.attributes.position;

for (let i = 0; i < vertexPositions.count; i++) {

    const x = vertexPositions.getX(i);
    const y = vertexPositions.getY(i);
    const z = vertexPositions.getZ(i);

    const variation = 0.88 + Math.random() * 0.24;

    vertexPositions.setXYZ(
        i,
        x * variation,
        y * variation,
        z * variation
    );

}

asteroidGeometry.computeVertexNormals();

const asteroidMaterial = new THREE.MeshStandardMaterial({
    color: 0x92877a,
    roughness: 1,
    metalness: 0.02,
    flatShading: true
});

const asteroid = new THREE.Mesh(
    asteroidGeometry,
    asteroidMaterial
);

asteroid.scale.set(1.2, 0.85, 1.1);

scene.add(asteroid);

// ==========================================
// 10. ASTEROID GLOW
// ==========================================

const asteroidGlow = new THREE.Mesh(
    new THREE.SphereGeometry(0.63, 32, 32),

    new THREE.MeshBasicMaterial({
        color: 0xffa45c,
        transparent: true,
        opacity: 0.10,
        side: THREE.BackSide,
        depthWrite: false
    })
);

asteroid.add(asteroidGlow);

// ==========================================
// 11. ASTEROID ORBIT
// ==========================================

// Illustrative orbital path, not real orbital data.

const orbitPoints = [];

for (let i = 0; i <= 400; i++) {

    const angle = (i / 400) * Math.PI * 2;

    orbitPoints.push(
        new THREE.Vector3(
            Math.cos(angle) * 5.2,
            Math.sin(angle) * 1.2,
            Math.sin(angle) * 2.2
        )
    );

}

const orbitGeometry = new THREE.BufferGeometry()
    .setFromPoints(orbitPoints);

const orbitMaterial = new THREE.LineBasicMaterial({
    color: 0x20cfff,
    transparent: true,
    opacity: 0.65
});

const orbit = new THREE.LineLoop(
    orbitGeometry,
    orbitMaterial
);

scene.add(orbit);

// ==========================================
// 12. ASTEROID MOVEMENT TRAIL
// ==========================================

const TRAIL_LENGTH = 100;

const trailGeometry = new THREE.BufferGeometry();

const trailPositions = new Float32Array(
    TRAIL_LENGTH * 3
);

trailGeometry.setAttribute(
    "position",
    new THREE.BufferAttribute(trailPositions, 3)
);

const trailMaterial = new THREE.LineBasicMaterial({
    color: 0xffa45c,
    transparent: true,
    opacity: 0.75
});

const trail = new THREE.Line(
    trailGeometry,
    trailMaterial
);

scene.add(trail);

// ==========================================
// 13. SIMULATION CONTROLS
// ==========================================

let playing = true;
let progress = 0;

const status = document.getElementById("sim-status");

const playButton = document.getElementById("play-btn");
const pauseButton = document.getElementById("pause-btn");
const resetButton = document.getElementById("reset-btn");

if (!playButton || !pauseButton || !resetButton || !status) {
    throw new Error("Simulation controls missing from encounter.html");
}

playButton.onclick = () => {

    playing = true;
    status.textContent = "RUNNING";

};

pauseButton.onclick = () => {

    playing = false;
    status.textContent = "PAUSED";

};

resetButton.onclick = () => {

    progress = 0;
    playing = true;
    status.textContent = "RUNNING";

};

// ==========================================
// 14. ASTEROID POSITION CALCULATION
// ==========================================

function updateAsteroidPosition(angle) {

    asteroid.position.set(
        Math.cos(angle) * 5.2,
        Math.sin(angle) * 1.2,
        Math.sin(angle) * 2.2
    );

}

// ==========================================
// 15. TRAIL UPDATE
// ==========================================

function updateTrail(angle) {

    const positions = trail.geometry.attributes.position.array;

    for (let i = 0; i < TRAIL_LENGTH; i++) {

        const trailAngle = angle - i * 0.018;

        positions[i * 3] =
            Math.cos(trailAngle) * 5.2;

        positions[i * 3 + 1] =
            Math.sin(trailAngle) * 1.2;

        positions[i * 3 + 2] =
            Math.sin(trailAngle) * 2.2;

    }

    trail.geometry.attributes.position.needsUpdate = true;

}

// ==========================================
// 16. ANIMATION ENGINE
// ==========================================

const clock = new THREE.Clock();

function animate() {

    requestAnimationFrame(animate);

    const delta = Math.min(clock.getDelta(), 0.05);

    if (playing) {

        progress += delta * 0.18;

        earth.rotation.y += delta * 0.12;

        clouds.rotation.y += delta * 0.15;

        asteroid.rotation.x += delta * 0.8;

        asteroid.rotation.y += delta * 1.0;

        stars.rotation.y += delta * 0.004;

    }

    updateAsteroidPosition(progress);

    updateTrail(progress);

    controls.update();

    renderer.render(scene, camera);

}

// Initial positions

updateAsteroidPosition(progress);
updateTrail(progress);

animate();

// ==========================================
// 17. RESPONSIVE WINDOW
// ==========================================

window.addEventListener("resize", () => {

    camera.aspect = window.innerWidth / window.innerHeight;

    camera.updateProjectionMatrix();

    renderer.setSize(
        window.innerWidth,
        window.innerHeight
    );

    renderer.setPixelRatio(
        Math.min(window.devicePixelRatio, 2)
    );

});
