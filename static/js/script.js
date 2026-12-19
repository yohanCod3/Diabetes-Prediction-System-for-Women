function resetPredictionForm() {
    const form = document.getElementById("predictionForm");
    if (!form) return;

    const inputs = form.querySelectorAll("input");
    inputs.forEach((input) => {
        input.value = "";
    });
}

// Animasi 3D Three.js untuk Hero Section
document.addEventListener("DOMContentLoaded", () => {
    const canvas = document.getElementById("heroCanvas");
    if (!canvas || typeof THREE === "undefined") return;

    const container = canvas.parentElement;
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(
        55,
        container.clientWidth / container.clientHeight,
        0.1,
        1000
    );
    camera.position.z = 5;

    const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(container.clientWidth, container.clientHeight);

    // Grup utama bola jaringan 3D (simbol AI & indikator kesehatan)
    const group = new THREE.Group();
    scene.add(group);

    // Posisi objek sedikit ke kanan pada desktop agar tidak mengganggu teks
    if (window.innerWidth > 992) {
        group.position.x = 2.0;
    }

    // 1. Wireframe Icosahedron (struktur geometris 3D)
    const icoGeo = new THREE.IcosahedronGeometry(1.7, 2);
    const wireMat = new THREE.MeshBasicMaterial({
        color: 0x38bdf8,
        wireframe: true,
        transparent: true,
        opacity: 0.25
    });
    const wireMesh = new THREE.Mesh(icoGeo, wireMat);
    group.add(wireMesh);

    // 2. Titik-titik partikel di permukaan
    const pointsMat = new THREE.PointsMaterial({
        color: 0x2dd4bf,
        size: 0.06,
        transparent: true,
        opacity: 0.9
    });
    const pointsMesh = new THREE.Points(icoGeo, pointsMat);
    group.add(pointsMesh);

    // 3. Cincin orbit 3D
    const ringGeo = new THREE.TorusGeometry(2.35, 0.015, 16, 100);
    const ringMat = new THREE.MeshBasicMaterial({
        color: 0x7dd3fc,
        transparent: true,
        opacity: 0.35
    });
    const ring = new THREE.Mesh(ringGeo, ringMat);
    ring.rotation.x = Math.PI / 2.6;
    group.add(ring);

    // Interaksi halus dengan gerakan mouse
    let mouseX = 0;
    let mouseY = 0;
    container.addEventListener("mousemove", (e) => {
        const rect = container.getBoundingClientRect();
        mouseX = ((e.clientX - rect.left) / rect.width - 0.5) * 0.6;
        mouseY = ((e.clientY - rect.top) / rect.height - 0.5) * 0.6;
    });

    function animate() {
        requestAnimationFrame(animate);
        group.rotation.y += 0.004;
        group.rotation.x += (mouseY * 0.5 - group.rotation.x) * 0.03;
        group.rotation.z += (mouseX * 0.2 - group.rotation.z) * 0.03;
        ring.rotation.z -= 0.003;
        renderer.render(scene, camera);
    }
    animate();

    // Responsif saat ukuran layar berubah
    window.addEventListener("resize", () => {
        const w = container.clientWidth;
        const h = container.clientHeight;
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
        renderer.setSize(w, h);
        group.position.x = window.innerWidth > 992 ? 2.0 : 0;
    });
});

// === DARK MODE TOGGLE ===
function applyTheme(theme) {
    document.documentElement.setAttribute("data-bs-theme", theme);
    localStorage.setItem("dps-theme", theme);

    const icon = document.getElementById("themeIcon");
    if (icon) {
        icon.className = theme === "dark" ? "bi bi-sun-fill text-warning" : "bi bi-moon-stars-fill";
    }
}

document.addEventListener("DOMContentLoaded", () => {
    const savedTheme = localStorage.getItem("dps-theme") || "light";
    applyTheme(savedTheme);

    const toggleBtn = document.getElementById("themeToggle");
    if (toggleBtn) {
        toggleBtn.addEventListener("click", () => {
            const current = document.documentElement.getAttribute("data-bs-theme") || "light";
            applyTheme(current === "dark" ? "light" : "dark");
        });
    }
});