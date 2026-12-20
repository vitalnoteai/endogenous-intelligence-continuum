// Orthographic 3D scene. The camera orbits the site in model coordinates.
let az = 0.61,
  el = 0.48,
  zoom = 1,
  exploded = false,
  modelObserver;
function station(canvas) {
  modelObserver?.disconnect();
  if (!canvas) return;
  let drag = false,
    px,
    py;
  canvas.onpointerdown = (e) => {
    px = e.clientX;
    py = e.clientY;
    drag = true;
    canvas.setPointerCapture(e.pointerId);
  };
  canvas.onpointermove = (e) => {
    if (!drag) return;
    az += (e.clientX - px) * 0.009;
    el = Math.max(0.16, Math.min(1.36, el + (e.clientY - py) * 0.007));
    px = e.clientX;
    py = e.clientY;
    drawStation();
  };
  canvas.onpointerup = canvas.onpointercancel = () => (drag = false);
  canvas.onkeydown = (e) => {
    if (['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown'].includes(e.key)) {
      e.preventDefault();
      az += e.key === 'ArrowRight' ? 0.17 : e.key === 'ArrowLeft' ? -0.17 : 0;
      el = Math.min(
        1.35,
        Math.max(0.16, el + (e.key === 'ArrowUp' ? 0.1 : e.key === 'ArrowDown' ? -0.1 : 0)),
      );
      drawStation();
    }
  };
  modelObserver = new ResizeObserver(drawStation);
  modelObserver.observe(canvas);
  drawStation();
}
function camera(action) {
  if (action === 'reset') {
    az = 0.61;
    el = 0.48;
    zoom = 1;
    exploded = false;
  } else if (action === 'parts') {
    exploded = !exploded;
    document.querySelector('#explode')?.classList.toggle('mint', exploded);
  } else zoom = Math.min(2.4, Math.max(0.62, zoom + action));
  drawStation();
}
function drawStation() {
  const cv = document.querySelector('#model');
  if (!cv || !cv.clientWidth) return;
  let W = cv.clientWidth,
    H = cv.clientHeight,
    dpr = Math.min(2, window.devicePixelRatio || 1);
  cv.width = W * dpr;
  cv.height = H * dpr;
  let g = cv.getContext('2d');
  g.scale(dpr, dpr);
  g.lineJoin = 'round';
  let s = Math.min(W / 12.4, H / (exploded ? 10 : 8.25)) * zoom,
    c = Math.cos(az),
    a = Math.sin(az),
    b = Math.sin(el),
    d = Math.cos(el);
  const project = ([x, y, z]) => [
    W / 2 + (x * c - y * a) * s,
    H * 0.5 + (exploded ? 2.05 : 1.48) * s + ((x * a + y * c) * b - z * d) * s,
  ];
  const poly = (points, fill, stroke, width = 0.65, close = true) => {
    g.beginPath();
    points.map((p) => project(p)).forEach(([x, y], k) => (k ? g.lineTo(x, y) : g.moveTo(x, y)));
    if (close) g.closePath();
    if (fill) {
      g.fillStyle = fill;
      g.fill();
    }
    if (stroke) {
      g.strokeStyle = stroke;
      g.lineWidth = width;
      g.stroke();
    }
  };
  const L = (p, q, color, width = 1) => poly([p, q], null, color, width, false);
  for (let i = -23; i <= 23; i++) {
    let color = i % 5 ? '#79b2c019' : '#7ef6fc2b';
    L([-25, i, -0.21], [25, i, -0.21], color, 0.63);
    L([i, -25, -0.21], [i, 25, -0.21], color, 0.63);
  }
  function box(x, y, z, w, v, h, pal, stroke = '#091a2999', slope = 0) {
    const p = (i, j, k) => [x + w * i, y + v * j, z + h * k + slope * v * j],
      f = a > 0 ? 1 : 0,
      l = c > 0 ? 1 : 0;
    poly([p(f, 0, 0), p(f, 1, 0), p(f, 1, 1), p(f, 0, 1)], pal[2], stroke);
    poly([p(0, l, 0), p(1, l, 0), p(1, l, 1), p(0, l, 1)], pal[1], stroke);
    poly([p(0, 0, 1), p(1, 0, 1), p(1, 1, 1), p(0, 1, 1)], pal[0], stroke);
  }
  const stone = ['#526775', '#364955', '#263641'],
    steel = ['#e8f0ef', '#afc1c7', '#6f8993'],
    black = ['#395262', '#233744', '#102532'],
    glass = ['#7bdee2', '#286173', '#16435b'],
    teal = ['#91ffec', '#45d9c7', '#2c948f'];
  g.shadowColor = '#03090a';
  g.shadowOffsetY = 10;
  g.shadowBlur = 17;
  box(-4.65, -2.85, -0.2, 9.3, 5.7, 0.22, stone);
  g.shadowColor = 'transparent';
  g.shadowBlur = g.shadowOffsetY = 0;
  for (let i = -4; i < 5; i++) L([i, -2.8, 0.03], [i, 2.8, 0.03], '#1d3346', 0.65);
  for (let i = -2; i < 3; i++) L([-4.6, i, 0.03], [4.6, i, 0.03], '#1d3346', 0.65);
  for (let x of [-4.45, 4.45])
    for (let y of [-2.65, 2.65]) box(x - 0.09, y - 0.09, 0.03, 0.18, 0.18, 0.04, teal);
  function building() {
    box(-3.7, -1.94, 0.05, 5.7, 3.88, 0.29, black);
    box(-3.55, -1.8, 0.34, 5.4, 3.6, 2.36, steel);
    for (let sign of [-1, 1]) {
      if (c * sign > 0) {
        const wall = sign > 0 ? 1.81 : -1.81;
        for (let i = 0; i <= 37; i++) {
          let x = -3.49 + i * 0.142;
          L([x, wall, 0.38], [x, wall, 2.68], '#5e788777', 0.7);
        }
        for (let i = 0; i < 3; i++) {
          let x = -3.27 + i * 1.04;
          box(x, wall - 0.05, 1.08, 1, 0.1, 1.27, black);
          box(x + 0.065, wall - 0.064, 1.15, 0.87, 0.128, 1.12, glass);
          L([x + 0.1, wall + sign * 0.07, 2.21], [x + 0.9, wall + sign * 0.07, 2.21], '#b6f5fc', 1);
        }
        box(0.4, wall - 0.06, 0.36, 1.12, 0.12, 2.09, black);
        box(0.5, wall - 0.076, 0.41, 0.92, 0.152, 1.95, stone);
        box(0.58, wall - 0.09, 1.49, 0.76, 0.18, 0.62, glass);
        box(1.23, wall - 0.1, 1.2, 0.15, 0.2, 0.06, teal);
        if (sign === 1) {
          box(0.16, 1.9, 0.03, 1.55, 0.62, 0.13, stone);
          box(0.16, 1.9, 0.16, 1.55, 0.32, 0.15, steel);
        }
      }
      if (a * sign > 0) {
        let x = sign === 1 ? 1.85 : -3.55;
        for (let i = 0; i < 20; i++) {
          let y = -1.75 + i * 0.18;
          L([x, y, 0.39], [x, y, 2.69], '#45647988', 0.7);
        }
        box(x - 0.035, -1.23, 1.3, 0.07, 2.46, 1.05, black);
        for (let i = 0; i < 9; i++) box(x - 0.055, -1.17, 1.38 + i * 0.105, 0.11, 2.34, 0.035, stone);
      }
    }
    box(-3.7, -1.92, 2.7, 5.7, 3.84, 0.15, black);
    box(-3.7, -1.93, 2.84, 5.7, 3.86, 0.055, teal);
    for (let x of [-3.25, 1.32])
      for (let y of [-1.6, 1.6]) box(x, y, 2.9, 0.09, 0.09, 0.55 - 0.1 * y, black);
    let roof = 3.69 + (exploded ? 1.27 : 0);
    if (exploded)
      for (let x of [-3.25, 1.32])
        for (let y of [-1.6, 1.6]) L([x, y, 3.32], [x, y, roof - 0.25], '#79ecdd88', 1);
    box(-3.96, -2.24, roof, 6.22, 4.48, 0.105, steel, '#628198', -0.095);
    for (let i = 0; i < 5; i++)
      for (let j = 0; j < 3; j++) {
        let x = -3.89 + i * 1.225,
          y = -2.17 + j * 1.47,
          z = roof + 0.121 - (y + 2.24) * 0.095;
        box(x, y, z, 1.18, 1.41, 0.025, ['#163a62', '#142b4c', '#1d3350'], '#60a2ce', -0.095);
        for (let k = 1; k < 6; k++)
          L(
            [x + (k * 1.18) / 6, y, z + 0.03],
            [x + (k * 1.18) / 6, y + 1.41, z - 0.104],
            '#679acb',
            0.52,
          );
        for (let k = 1; k < 8; k++)
          L(
            [x, y + (k * 1.41) / 8, z + 0.03 - k * 0.01675],
            [x + 1.18, y + (k * 1.41) / 8, z + 0.03 - k * 0.01675],
            '#5988ad',
            0.53,
          );
      }
  }
  function batteries() {
    let n = Math.min(8, Math.ceil(state.battery / 6)),
      x = 2.61,
      y = -1.35;
    box(x - 0.12, y - 0.19, 0.04, 1.47, 3.08, 0.21, black);
    for (let j of c > 0 ? [0, 1] : [1, 0]) {
      let offset = exploded ? 0.18 : 0;
      for (let k = 0; k < Math.ceil((n - j) / 2); k++) {
        let z = 0.27 + k * (0.53 + offset),
          yy = y + j * 1.44;
        box(x, yy, z, 1.23, 1.26, 0.49, steel);
        box(x - 0.01, yy - 0.01, z + 0.38, 1.25, 1.28, 0.08, black);
        if (a > 0) box(x + 1.23, yy + 0.14, z + 0.16, 0.02, 0.47, 0.08, teal);
        if (c > 0) box(x + 0.14, yy + 1.26, z + 0.16, 0.49, 0.02, 0.07, teal);
      }
    }
  }
  if (a > 0) {
    building();
    batteries();
  } else {
    batteries();
    building();
  }
}
