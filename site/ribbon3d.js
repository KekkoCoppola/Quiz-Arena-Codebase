import * as THREE from '../client/shared/vendor/three/three.module.min.js';

function createGrainTexture() {
  const size = 256;
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d');

  ctx.fillStyle = '#808080';
  ctx.fillRect(0, 0, size, size);

  // Deterministic pseudo-random porous/inflatable speckle texture like Slush 3D tube
  let seed = 4219;
  const rand = () => {
    seed = (seed * 16807) % 2147483647;
    return (seed - 1) / 2147483646;
  };

  for (let i = 0; i < 4200; i++) {
    const x = rand() * size;
    const y = rand() * size;
    const r = 0.6 + rand() * 2.1;
    const v = rand() > 0.45 ? 215 + Math.floor(rand() * 40) : 45 + Math.floor(rand() * 55);
    ctx.fillStyle = `rgba(${v},${v},${v},0.45)`;
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill();
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(16, 4);
  return tex;
}

function initHeroRibbon() {
  const canvas = document.querySelector('[data-ribbon-canvas]');
  const stage = document.querySelector('.hero-sticky-stage');
  const fallback = document.querySelector('[data-ribbon-fallback]');
  if (!canvas || !stage) return;

  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: 'high-performance' });
  } catch {
    return;
  }

  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(42, 16 / 10, 0.1, 100);
  camera.position.set(0, 0, 12.2);

  // Studio lights for inflatable #4da2ff specular & soft bounce
  const hemi = new THREE.HemisphereLight('#dceeff', '#124c9e', 1.45);
  scene.add(hemi);

  const key = new THREE.DirectionalLight('#ffffff', 2.1);
  key.position.set(-5, 7, 9);
  scene.add(key);

  const rim = new THREE.DirectionalLight('#9dd0ff', 1.1);
  rim.position.set(7, -5, 4);
  scene.add(rim);

  // Looping 3D spline matching Slush hero S-curve with clean front/back depth separation
  const curve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(-12.5, -5.8, -2.0),
    new THREE.Vector3(-7.6, -0.4, 0.2),
    new THREE.Vector3(-3.8, 4.2, 1.4),
    new THREE.Vector3(0.4, 2.8, -1.6),
    new THREE.Vector3(-1.2, -2.8, -0.4),
    new THREE.Vector3(3.6, -2.9, 2.0),
    new THREE.Vector3(6.4, 2.8, -0.2),
    new THREE.Vector3(4.0, 3.6, -2.4),
    new THREE.Vector3(5.2, -0.6, -2.6),
    new THREE.Vector3(9.4, -5.0, 1.4),
    new THREE.Vector3(12.8, 0.2, -0.8),
  ]);

  const tubeGeom = new THREE.TubeGeometry(curve, 180, 1.32, 36, false);
  const grain = createGrainTexture();

  const material = new THREE.MeshStandardMaterial({
    color: '#4da2ff',
    roughness: 0.48,
    metalness: 0.04,
    bumpMap: grain,
    bumpScale: 0.08,
    roughnessMap: grain,
  });

  const ribbonMesh = new THREE.Mesh(tubeGeom, material);
  scene.add(ribbonMesh);

  if (fallback) fallback.style.display = 'none';

  let currentP = 0;

  function resize() {
    const w = stage.clientWidth || window.innerWidth;
    const h = stage.clientHeight || window.innerHeight;
    renderer.setSize(w, h, false);
    camera.aspect = w / Math.max(1, h);
    // Keep ribbon framing crisp across mobile portrait vs wide desktop
    const baseZ = camera.aspect < 1 ? 15.8 : 12.2;
    camera.position.z = baseZ - currentP * 1.4;
    camera.updateProjectionMatrix();
    render();
  }

  function render() {
    const p = currentP;
    const baseZ = camera.aspect < 1 ? 15.8 : 12.2;
    camera.position.z = baseZ - p * 1.6;
    camera.position.y = -p * 0.6;
    ribbonMesh.rotation.z = p * 0.28;
    ribbonMesh.rotation.x = p * 0.16;
    ribbonMesh.position.y = p * 0.8;
    renderer.render(scene, camera);
  }

  window.QuizRibbonSetProgress = (p) => {
    currentP = p;
    render();
  };

  window.addEventListener('resize', resize);
  resize();
}

initHeroRibbon();
