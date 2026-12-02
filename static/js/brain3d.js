/**
 * CEREBRO MED UMARBEK - Futuristic 3D Cybernetic Neural Brain
 * Built with Three.js (WebGL)
 * Features:
 * - High-definition volumetric 3D curved glowing brain (matching user's reference image)
 * - Additive neon blending: radiant cyan, violet, and deep blue neural glow
 * - 3D pulsing synaptic star flares (warm golden & cyan nodes)
 * - Fiber-optic neural light streams radiating into 3D space
 * - Instant, responsive 3D mouse tracking & drag rotation
 */

function initBrain3D(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    // 1. Scene, Camera, Renderer
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(
        45,
        container.clientWidth / container.clientHeight,
        0.1,
        2000
    );
    camera.position.set(0, 0, 210);

    const renderer = new THREE.WebGLRenderer({
        antialias: true,
        alpha: true,
        powerPreference: "high-performance"
    });
    renderer.setSize(container.clientWidth, container.clientHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    container.innerHTML = '';
    container.appendChild(renderer.domElement);

    // 2. Master 3D Group
    const brainMasterGroup = new THREE.Group();
    scene.add(brainMasterGroup);

    // Texture Loader
    const textureLoader = new THREE.TextureLoader();

    // Helper: Create Round Glowing Star Flare Texture (Canvas Sprite)
    function createStarFlareTexture(colorHex = '#38bdf8', coreColor = '#ffffff') {
        const canvas = document.createElement('canvas');
        canvas.width = 64;
        canvas.height = 64;
        const ctx = canvas.getContext('2d');

        const grad = ctx.createRadialGradient(32, 32, 0, 32, 32, 32);
        grad.addColorStop(0, coreColor);
        grad.addColorStop(0.2, colorHex);
        grad.addColorStop(0.5, 'rgba(59, 130, 246, 0.4)');
        grad.addColorStop(1, 'rgba(0, 0, 0, 0)');

        ctx.fillStyle = grad;
        ctx.fillRect(0, 0, 64, 64);

        const tex = new THREE.CanvasTexture(canvas);
        tex.needsUpdate = true;
        return tex;
    }

    const cyanStarTex = createStarFlareTexture('#38bdf8', '#ffffff');
    const goldStarTex = createStarFlareTexture('#fbbf24', '#ffffff');

    // 3. Curved 3D Holographic Brain Layer (Matching Reference Image)
    textureLoader.load('/static/images/brain_hero.jpg', (texture) => {
        texture.generateMipmaps = true;
        texture.minFilter = THREE.LinearMipmapLinearFilter;

        // Create curved convex 3D geometry for volumetric appearance
        const width = 175;
        const height = 125;
        const segX = 48;
        const segY = 36;
        const planeGeo = new THREE.PlaneGeometry(width, height, segX, segY);

        const pos = planeGeo.attributes.position;
        for (let i = 0; i < pos.count; i++) {
            const x = pos.getX(i);
            const y = pos.getY(i);
            // Calculate distance from center to curve edges backwards in Z (3D spherical convex depth)
            const normX = x / (width / 2);
            const normY = y / (height / 2);
            const distSq = normX * normX + normY * normY;
            const z = -Math.max(0, distSq) * 22; // Convex curved depth
            pos.setZ(i, z);
        }
        planeGeo.computeVertexNormals();

        // Additive blending makes the black background 100% invisible,
        // leaving the neon cyan/violet brain glowing vibrantly in 3D!
        const brainMat = new THREE.MeshBasicMaterial({
            map: texture,
            transparent: true,
            opacity: 0.98,
            blending: THREE.AdditiveBlending,
            depthWrite: false,
            side: THREE.DoubleSide
        });

        const brainMesh = new THREE.Mesh(planeGeo, brainMat);
        brainMasterGroup.add(brainMesh);

        // Secondary subtle backing glow mesh for depth
        const glowMat = new THREE.MeshBasicMaterial({
            map: texture,
            transparent: true,
            opacity: 0.35,
            blending: THREE.AdditiveBlending,
            depthWrite: false
        });
        const glowMesh = new THREE.Mesh(planeGeo, glowMat);
        glowMesh.position.z = -12;
        glowMesh.scale.set(1.06, 1.06, 1.06);
        brainMasterGroup.add(glowMesh);
    });

    // 4. Glowing Synaptic Star Nodes (Golden & Cyan Active Neurons)
    const starCount = 180;
    const starGeo = new THREE.BufferGeometry();
    const starPositions = new Float32Array(starCount * 3);
    const starColors = new Float32Array(starCount * 3);
    const starScales = new Float32Array(starCount);
    const starPhases = [];

    // Distribute star flares across the brain silhouette
    for (let s = 0; s < starCount; s++) {
        // Approximate brain contour distribution
        const angle = Math.random() * Math.PI * 2;
        const radius = Math.random() * 52;
        const sx = Math.cos(angle) * (radius * 1.25);
        const sy = Math.sin(angle) * (radius * 0.9) + 4;
        const sz = (Math.random() - 0.5) * 28 + 4; // Near surface

        starPositions[s * 3] = sx;
        starPositions[s * 3 + 1] = sy;
        starPositions[s * 3 + 2] = sz;

        // Alternate golden/amber and electric cyan stars as in the reference image
        const isGold = Math.random() > 0.45;
        if (isGold) {
            starColors[s * 3] = 0.98; // R
            starColors[s * 3 + 1] = 0.75; // G
            starColors[s * 3 + 2] = 0.25; // B (Amber-Gold)
        } else {
            starColors[s * 3] = 0.22;
            starColors[s * 3 + 1] = 0.74;
            starColors[s * 3 + 2] = 0.97; // Cyan
        }

        starScales[s] = Math.random() * 8.0 + 4.5;
        starPhases.push(Math.random() * Math.PI * 2);
    }

    starGeo.setAttribute('position', new THREE.BufferAttribute(starPositions, 3));
    starGeo.setAttribute('color', new THREE.BufferAttribute(starColors, 3));

    const starMaterial = new THREE.PointsMaterial({
        size: 7.5,
        map: goldStarTex,
        vertexColors: true,
        transparent: true,
        opacity: 0.95,
        blending: THREE.AdditiveBlending,
        depthWrite: false
    });

    const starSystem = new THREE.Points(starGeo, starMaterial);
    brainMasterGroup.add(starSystem);

    // 5. Streaming Fiber-Optic Neural Axon Trails
    const streamLineGroup = new THREE.Group();
    brainMasterGroup.add(streamLineGroup);

    const streamTrails = [];
    const trailCount = 28;

    for (let t = 0; t < trailCount; t++) {
        const side = t % 2 === 0 ? 1 : -1;
        const startX = side * (Math.random() * 25 + 10);
        const startY = -Math.random() * 20 - 15; // lower brainstem/occipital
        const startZ = (Math.random() - 0.5) * 15;

        // Curve radiating outward into deep space
        const points = [];
        const segs = 18;
        for (let j = 0; j <= segs; j++) {
            const progress = j / segs;
            const px = startX + side * Math.pow(progress, 1.4) * 95;
            const py = startY - Math.pow(progress, 1.2) * 65 + Math.sin(progress * 6 + t) * 6;
            const pz = startZ - Math.pow(progress, 1.3) * 70;
            points.push(new THREE.Vector3(px, py, pz));
        }

        const curve = new THREE.CatmullRomCurve3(points);
        const curveGeo = new THREE.BufferGeometry().setFromPoints(curve.getPoints(24));
        const curveMat = new THREE.LineBasicMaterial({
            color: t % 3 === 0 ? 0x818cf8 : (t % 3 === 1 ? 0x38bdf8 : 0xc084fc),
            transparent: true,
            opacity: 0.35 + Math.random() * 0.3,
            blending: THREE.AdditiveBlending
        });

        const line = new THREE.Line(curveGeo, curveMat);
        streamLineGroup.add(line);
        streamTrails.push({ curve, t });
    }

    // 6. Ambient Floating Synaptic Dust (3D Depth Field)
    const dustCount = 450;
    const dustGeo = new THREE.BufferGeometry();
    const dustPositions = new Float32Array(dustCount * 3);
    const dustColors = new Float32Array(dustCount * 3);

    for (let d = 0; d < dustCount; d++) {
        dustPositions[d * 3] = (Math.random() - 0.5) * 320;
        dustPositions[d * 3 + 1] = (Math.random() - 0.5) * 220;
        dustPositions[d * 3 + 2] = (Math.random() - 0.5) * 180;

        const isViolet = Math.random() > 0.6;
        dustColors[d * 3] = isViolet ? 0.65 : 0.2;
        dustColors[d * 3 + 1] = isViolet ? 0.35 : 0.7;
        dustColors[d * 3 + 2] = 0.95;
    }

    dustGeo.setAttribute('position', new THREE.BufferAttribute(dustPositions, 3));
    dustGeo.setAttribute('color', new THREE.BufferAttribute(dustColors, 3));

    const dustMat = new THREE.PointsMaterial({
        size: 3.5,
        map: cyanStarTex,
        vertexColors: true,
        transparent: true,
        opacity: 0.65,
        blending: THREE.AdditiveBlending,
        depthWrite: false
    });

    const dustSystem = new THREE.Points(dustGeo, dustMat);
    brainMasterGroup.add(dustSystem);

    // 7. Interactive 3D Mouse Movement & Dragging
    let targetRotationY = 0;
    let targetRotationX = 0;
    let currentRotationY = 0;
    let currentRotationX = 0;

    let isUserDragging = false;
    let prevMouseX = 0;
    let prevMouseY = 0;
    let dragVelocityY = 0;
    let dragVelocityX = 0;

    // Track mouse over entire window
    window.addEventListener('mousemove', (e) => {
        const windowWidth = window.innerWidth;
        const windowHeight = window.innerHeight;

        // Normalized mouse: -1 to +1
        const normX = (e.clientX / windowWidth) * 2 - 1;
        const normY = (e.clientY / windowHeight) * 2 - 1;

        if (!isUserDragging) {
            // Immediate, natural 3D tilt tracking:
            // Mouse moves right -> brain turns right
            // Mouse moves up -> brain tilts up
            targetRotationY = normX * 0.55;
            targetRotationX = -normY * 0.35;
        } else {
            const deltaX = e.clientX - prevMouseX;
            const deltaY = e.clientY - prevMouseY;
            dragVelocityY = deltaX * 0.007;
            dragVelocityX = deltaY * 0.007;
            targetRotationY += dragVelocityY;
            targetRotationX += dragVelocityX;
            prevMouseX = e.clientX;
            prevMouseY = e.clientY;
        }
    });

    // Dragging support
    window.addEventListener('mousedown', (e) => {
        // Only if clicking hero area
        if (e.clientY < window.innerHeight * 0.85) {
            isUserDragging = true;
            prevMouseX = e.clientX;
            prevMouseY = e.clientY;
        }
    });

    window.addEventListener('mouseup', () => {
        isUserDragging = false;
    });

    // Touch support for mobile
    window.addEventListener('touchmove', (e) => {
        if (e.touches.length > 0) {
            const touch = e.touches[0];
            const normX = (touch.clientX / window.innerWidth) * 2 - 1;
            const normY = (touch.clientY / window.innerHeight) * 2 - 1;
            targetRotationY = normX * 0.7;
            targetRotationX = -normY * 0.45;
        }
    }, { passive: true });

    // 8. Animation & Render Loop
    const clock = new THREE.Clock();

    function animate() {
        requestAnimationFrame(animate);

        const elapsedTime = clock.getElapsedTime();

        // Inertia damping for drag
        if (isUserDragging) {
            targetRotationY += dragVelocityY;
            targetRotationX += dragVelocityX;
            dragVelocityY *= 0.92;
            dragVelocityX *= 0.92;
        }

        // Smooth Lerp Damping towards target mouse angle
        currentRotationY += (targetRotationY - currentRotationY) * 0.08;
        currentRotationX += (targetRotationX - currentRotationX) * 0.08;

        // Apply 3D rotation: base organic subtle breathing + responsive mouse rotation
        const floatYaw = Math.sin(elapsedTime * 0.6) * 0.04;
        const floatPitch = Math.cos(elapsedTime * 0.8) * 0.03;
        const floatRoll = Math.sin(elapsedTime * 0.5) * 0.02;

        brainMasterGroup.rotation.y = currentRotationY + floatYaw;
        brainMasterGroup.rotation.x = currentRotationX + floatPitch;
        brainMasterGroup.rotation.z = floatRoll + (currentRotationY * 0.15);

        // Subtle biological rhythmic breathing scale
        const breathe = 1.0 + Math.sin(elapsedTime * 1.5) * 0.018;
        brainMasterGroup.scale.set(breathe, breathe, breathe);

        // Synaptic star pulses (flicker and twinkle)
        starMaterial.size = 7.0 + Math.sin(elapsedTime * 4.0) * 2.0;

        // Slow drift of ambient dust particles
        dustSystem.rotation.y = elapsedTime * 0.03;
        dustSystem.rotation.x = Math.sin(elapsedTime * 0.02) * 0.05;

        renderer.render(scene, camera);
    }

    animate();

    // 9. Resize Handling
    window.addEventListener('resize', () => {
        if (!container) return;
        camera.aspect = container.clientWidth / container.clientHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(container.clientWidth, container.clientHeight);
    });
}

// Auto Init
document.addEventListener('DOMContentLoaded', () => {
    initBrain3D('brain-3d-canvas');
});
