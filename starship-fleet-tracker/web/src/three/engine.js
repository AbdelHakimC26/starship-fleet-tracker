/**
 * Stackwatch 3D: a small WebGL renderer with no dependencies.
 *
 * It knows just enough to show our vehicles well: stainless steel with
 * reflections, heat-shield tiles, cryo frost, engine plumes, soft contact
 * shadows, orbiting with a finger or a mouse, and taps on things marked as
 * pickable. Everything is drawn from simple shapes (see geometry.js), so
 * there are no model files to download.
 *
 * World units: y is up, and 1 unit is one vehicle radius (about 4.5 m).
 */

const VERT = `
attribute vec3 aPos;
attribute vec3 aNormal;
uniform mat4 uModel;
uniform mat3 uNormalMat;
uniform mat4 uViewProj;
varying vec3 vWorld;
varying vec3 vNormal;
varying vec3 vLocal;
void main() {
  vec4 world = uModel * vec4(aPos, 1.0);
  vWorld = world.xyz;
  vNormal = uNormalMat * aNormal;
  vLocal = aPos;
  gl_Position = uViewProj * world;
}`;

const PRECISION = `
#ifdef GL_FRAGMENT_PRECISION_HIGH
precision highp float;
#else
precision mediump float;
#endif
`;

// Opaque surfaces. uKind: 0 steel, 1 matte, 2 ground, 3 water, 4 lattice, 5 building.
const SOLID_FRAG = `${PRECISION}
varying vec3 vWorld;
varying vec3 vNormal;
varying vec3 vLocal;
uniform vec3 uCamPos;
uniform vec3 uColor;
uniform float uKind;
uniform float uTiles;
uniform float uFrost;
uniform vec2 uFrostRange;
uniform float uTime;
uniform vec3 uEmissive;
uniform vec3 uFogColor;
uniform float uFogFar;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }

void main() {
  vec3 n = normalize(vNormal);
  vec3 v = normalize(uCamPos - vWorld);
  vec3 col = uColor;
  float metal = 0.0;
  float gloss = 0.3;

  if (uKind < 0.5) {
    metal = 0.92;
    gloss = 0.85;
    if (uTiles > 0.5 && vLocal.z < 0.0) {
      vec2 g = vec2(atan(vLocal.x, -vLocal.z) * 7.0, vLocal.y * 2.6);
      g.x += mod(floor(g.y), 2.0) * 0.5;
      vec2 f = fract(g);
      float edge = min(min(f.x, 1.0 - f.x), min(f.y, 1.0 - f.y));
      col = mix(vec3(0.012), vec3(0.055, 0.06, 0.068) + 0.02 * hash(floor(g)), smoothstep(0.02, 0.07, edge));
      metal = 0.0;
      gloss = 0.3;
    }
  } else if (uKind < 1.5) {
    gloss = 0.25;
  } else if (uKind < 2.5) {
    vec2 g = abs(fract(vWorld.xz / 6.0) - 0.5);
    col *= 1.0 + 0.55 * smoothstep(0.465, 0.49, max(g.x, g.y));
    gloss = 0.05;
  } else if (uKind < 3.5) {
    n = normalize(vec3(sin(vWorld.x * 0.4 + uTime * 0.9) * 0.05, 1.0, cos(vWorld.z * 0.33 + uTime * 0.7) * 0.05));
    metal = 0.55;
    gloss = 0.9;
  } else if (uKind < 4.5) {
    float a = fract((vLocal.y + vLocal.x + vLocal.z) * 0.9);
    float b = fract((vLocal.y - vLocal.x - vLocal.z) * 0.9);
    float rung = fract(vLocal.y * 0.9);
    float bars = max(max(step(0.88, a), step(0.88, b)), step(0.9, rung));
    col = mix(col * 0.3, col, bars);
    metal = 0.35;
    gloss = 0.45;
  } else {
    float seam = max(step(0.95, fract((vLocal.x + vLocal.z) * 0.45)), step(0.97, fract(vLocal.y * 0.22)));
    col *= 1.0 - 0.2 * seam;
    gloss = 0.3;
  }

  vec3 l = normalize(vec3(0.45, 0.8, 0.4));
  vec3 l2 = normalize(vec3(-0.6, 0.25, -0.75));
  vec3 h = normalize(l + v);
  float diff = max(dot(n, l), 0.0);
  float fill = max(dot(n, l2), 0.0);
  float spec = pow(max(dot(n, h), 0.0), mix(6.0, 90.0, gloss)) * gloss;
  float fres = pow(1.0 - max(dot(n, v), 0.0), 3.0);
  vec3 r = reflect(-v, n);
  vec3 env = mix(vec3(0.06, 0.07, 0.09), vec3(0.45, 0.53, 0.63), smoothstep(-0.15, 0.85, r.y));
  env += vec3(1.0, 0.55, 0.28) * exp(-abs(r.y - 0.04) * 11.0) * 0.55;
  vec3 diffuseLit = col * (0.16 + 0.84 * diff) + col * fill * vec3(0.22, 0.3, 0.45);
  vec3 metalLit = col * env * 1.3 + col * diff * 0.22;
  vec3 c = mix(diffuseLit, metalLit, metal) + vec3(spec) * mix(0.3, 1.1, metal);
  c += fres * vec3(0.3, 0.45, 0.65) * 0.28;

  if (uFrost > 0.001 && uKind < 0.5) {
    float band = smoothstep(uFrostRange.x, uFrostRange.x + 0.5, vLocal.y)
      * (1.0 - smoothstep(uFrostRange.y - 0.5, uFrostRange.y, vLocal.y));
    float grain = hash(floor(vec2(atan(vLocal.x, vLocal.z) * 40.0, vLocal.y * 30.0)));
    vec3 frost = vec3(0.84, 0.91, 1.0) * (0.78 + 0.22 * grain) * (0.5 + 0.5 * diff);
    float k = uFrost * band;
    c = mix(c, frost, k * 0.85);
    c += vec3(0.35, 0.65, 1.0) * fres * k * 0.8;
  }

  c += uEmissive;
  float d = length(uCamPos - vWorld);
  c = mix(c, uFogColor, smoothstep(uFogFar * 0.5, uFogFar, d));
  gl_FragColor = vec4(c, 1.0);
}`;

// See-through effects. uSoft: 0 contact shadow, 1 engine plume, 2 pulsing selection ring.
const SOFT_FRAG = `${PRECISION}
varying vec3 vWorld;
varying vec3 vNormal;
varying vec3 vLocal;
uniform vec3 uCamPos;
uniform vec3 uColor;
uniform float uSoft;
uniform float uAlpha;
uniform float uTime;
uniform float uLength;

float hash(float x) { return fract(sin(x * 91.3458) * 47453.5453); }

void main() {
  if (uSoft < 0.5) {
    float a = 1.0 - smoothstep(0.0, 1.0, length(vLocal.xz));
    gl_FragColor = vec4(0.0, 0.0, 0.0, a * a * uAlpha);
  } else if (uSoft < 1.5) {
    float t = clamp(-vLocal.y / uLength, 0.0, 1.0);
    float body = pow(abs(dot(normalize(vNormal), normalize(uCamPos - vWorld))), 1.4);
    float flicker = 0.82 + 0.18 * sin(uTime * 47.0 + vLocal.y * 9.0) * (0.6 + 0.4 * hash(floor(uTime * 24.0)));
    vec3 core = mix(vec3(1.0, 0.96, 0.88), vec3(1.0, 0.45, 0.12), smoothstep(0.0, 0.5, t));
    float a = body * (1.0 - t) * (1.0 - 0.3 * t) * flicker * uAlpha;
    gl_FragColor = vec4(core * a, a);
  } else {
    float r = length(vLocal.xz);
    float a = smoothstep(0.72, 0.84, r) * (1.0 - smoothstep(0.9, 1.0, r));
    a *= (0.55 + 0.45 * sin(uTime * 3.2)) * uAlpha;
    gl_FragColor = vec4(uColor * a, a);
  }
}`;

// ---------------------------------------------------------------------------
// Matrices: column-major Float32Arrays, as WebGL expects.

export const m4 = {
  identity() {
    return new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);
  },
  multiply(a, b) {
    const o = new Float32Array(16);
    for (let c = 0; c < 4; c++) {
      for (let r = 0; r < 4; r++) {
        let s = 0;
        for (let k = 0; k < 4; k++) s += a[k * 4 + r] * b[c * 4 + k];
        o[c * 4 + r] = s;
      }
    }
    return o;
  },
  translation(x, y, z) {
    const m = m4.identity();
    m[12] = x;
    m[13] = y;
    m[14] = z;
    return m;
  },
  rotationY(a) {
    const c = Math.cos(a);
    const s = Math.sin(a);
    return new Float32Array([c, 0, -s, 0, 0, 1, 0, 0, s, 0, c, 0, 0, 0, 0, 1]);
  },
  scaling(s) {
    return new Float32Array([s, 0, 0, 0, 0, s, 0, 0, 0, 0, s, 0, 0, 0, 0, 1]);
  },
  perspective(fovy, aspect, near, far) {
    const f = 1 / Math.tan(fovy / 2);
    const nf = 1 / (near - far);
    return new Float32Array([f / aspect, 0, 0, 0, 0, f, 0, 0, 0, 0, (far + near) * nf, -1, 0, 0, 2 * far * near * nf, 0]);
  },
  lookAt(eye, target, up) {
    const z = normalize(sub(eye, target));
    const x = normalize(cross(up, z));
    const y = cross(z, x);
    return new Float32Array([
      x[0], y[0], z[0], 0,
      x[1], y[1], z[1], 0,
      x[2], y[2], z[2], 0,
      -dot(x, eye), -dot(y, eye), -dot(z, eye), 1,
    ]);
  },
  /** Apply a matrix to a point. */
  apply(m, p) {
    return [
      m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12],
      m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13],
      m[2] * p[0] + m[6] * p[1] + m[10] * p[2] + m[14],
    ];
  },
};

function sub(a, b) {
  return [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
}
function dot(a, b) {
  return a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
}
function cross(a, b) {
  return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
}
function normalize(a) {
  const l = Math.hypot(a[0], a[1], a[2]) || 1;
  return [a[0] / l, a[1] / l, a[2] / l];
}
function clamp(x, lo, hi) {
  return Math.min(hi, Math.max(lo, x));
}
function lerp(a, b, t) {
  return a + (b - a) * t;
}
/** The rotation part of a model matrix, for turning normals. */
export function normalMatrix(m) {
  return new Float32Array([m[0], m[1], m[2], m[4], m[5], m[6], m[8], m[9], m[10]]);
}

// ---------------------------------------------------------------------------

function makeProgram(gl, vertexSource, fragmentSource) {
  const program = gl.createProgram();
  for (const [type, source] of [
    [gl.VERTEX_SHADER, vertexSource],
    [gl.FRAGMENT_SHADER, fragmentSource],
  ]) {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
      console.warn("Stackwatch 3D: shader error", gl.getShaderInfoLog(shader));
      return null;
    }
    gl.attachShader(program, shader);
  }
  gl.bindAttribLocation(program, 0, "aPos");
  gl.bindAttribLocation(program, 1, "aNormal");
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
    console.warn("Stackwatch 3D: link error", gl.getProgramInfoLog(program));
    return null;
  }
  const uniforms = {};
  const count = gl.getProgramParameter(program, gl.ACTIVE_UNIFORMS);
  for (let i = 0; i < count; i++) {
    const info = gl.getActiveUniform(program, i);
    uniforms[info.name] = gl.getUniformLocation(program, info.name);
  }
  return { program, uniforms };
}

/**
 * Start drawing into `canvas`. Returns null when WebGL isn't available, so the
 * caller can show something else instead.
 *
 * options: camera {target, yaw, pitch, dist}, fov, background [r,g,b] (0..1) or
 * null for transparent, fogColor, fogFar, minDist, maxDist, minPitch, maxPitch,
 * autoRotate (radians per second), onTap(pickId | null), onFrame(project).
 */
export function createRenderer(canvas, options = {}) {
  const gl = canvas.getContext("webgl", { antialias: true, alpha: true, premultipliedAlpha: true });
  if (!gl) return null;
  const solid = makeProgram(gl, VERT, SOLID_FRAG);
  const soft = makeProgram(gl, VERT, SOFT_FRAG);
  if (!solid || !soft) return null;

  const opts = {
    background: null,
    fogColor: [0.043, 0.051, 0.063],
    fogFar: 1e6,
    fov: 35,
    camera: { target: [0, 5, 0], yaw: 0.5, pitch: 0.2, dist: 24 },
    minDist: 4,
    maxDist: 400,
    minPitch: -0.2,
    maxPitch: 1.35,
    autoRotate: 0,
    onTap: null,
    onFrame: null,
    ...options,
  };
  const cam = { ...opts.camera, target: [...opts.camera.target] };
  const objects = [];
  const fx = { frost: 0, fire: 0, frostTo: 0, fireTo: 0 };
  const drag = { on: false, x: 0, y: 0, moved: 0, id: null };
  let viewProj = m4.identity();
  let eye = [0, 0, 1];
  let raf = 0;
  let last = 0;
  let time = 0;
  let idleSince = -Infinity;
  let fly = null;
  let cssW = 0;
  let cssH = 0;

  function add(geometry, props = {}) {
    const pos = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, pos);
    gl.bufferData(gl.ARRAY_BUFFER, geometry.pos, gl.STATIC_DRAW);
    const nor = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, nor);
    gl.bufferData(gl.ARRAY_BUFFER, geometry.nor, gl.STATIC_DRAW);
    const object = {
      kind: 0,
      color: [0.74, 0.78, 0.82],
      tiles: false,
      frostRange: null,
      emissive: [0, 0, 0],
      model: m4.identity(),
      soft: null,
      alpha: 1,
      length: 1,
      only: null,
      pickId: null,
      pickPoints: null,
      visible: true,
      ...props,
      pos,
      nor,
      count: geometry.pos.length / 3,
    };
    object.normalMat = normalMatrix(object.model);
    objects.push(object);
    return object;
  }

  function setModel(object, model) {
    object.model = model;
    object.normalMat = normalMatrix(model);
  }

  function set(values) {
    if ("frost" in values) fx.frostTo = values.frost;
    if ("fire" in values) fx.fireTo = values.fire;
  }

  /** Glide the camera to a new view: any of target, yaw, pitch, dist. */
  function flyTo(view, ms = 900) {
    const to = { ...cam, ...view, target: [...(view.target ?? cam.target)] };
    while (to.yaw - cam.yaw > Math.PI) to.yaw -= Math.PI * 2;
    while (to.yaw - cam.yaw < -Math.PI) to.yaw += Math.PI * 2;
    fly = { from: { ...cam, target: [...cam.target] }, to, start: performance.now(), ms };
    idleSince = performance.now();
  }

  /** Screen position (CSS px) of a world point, or null when it's behind the camera. */
  function project(p) {
    const m = viewProj;
    const x = m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12];
    const y = m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13];
    const w = m[3] * p[0] + m[7] * p[1] + m[11] * p[2] + m[15];
    if (w <= 0.0001) return null;
    return [((x / w) * 0.5 + 0.5) * cssW, (1 - ((y / w) * 0.5 + 0.5)) * cssH];
  }

  function pick(x, y) {
    let best = null;
    let bestDistance = 44;
    for (const o of objects) {
      if (o.pickId == null || !o.pickPoints) continue;
      for (const point of o.pickPoints) {
        const s = project(point);
        if (!s) continue;
        const d = Math.hypot(s[0] - x, s[1] - y);
        if (d < bestDistance) {
          bestDistance = d;
          best = o.pickId;
        }
      }
    }
    return best;
  }

  function resize() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = canvas.clientWidth;
    const h = canvas.clientHeight;
    const pw = Math.max(1, Math.round(w * dpr));
    const ph = Math.max(1, Math.round(h * dpr));
    cssW = w;
    cssH = h;
    if (canvas.width !== pw || canvas.height !== ph) {
      canvas.width = pw;
      canvas.height = ph;
    }
  }

  function updateCamera(now, dt) {
    if (fly) {
      const k = Math.min(1, (now - fly.start) / fly.ms);
      const e = k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
      cam.yaw = lerp(fly.from.yaw, fly.to.yaw, e);
      cam.pitch = lerp(fly.from.pitch, fly.to.pitch, e);
      cam.dist = lerp(fly.from.dist, fly.to.dist, e);
      for (let i = 0; i < 3; i++) cam.target[i] = lerp(fly.from.target[i], fly.to.target[i], e);
      if (k >= 1) fly = null;
    } else if (opts.autoRotate && !drag.on && now - idleSince > 2500) {
      cam.yaw += opts.autoRotate * dt;
    }
    const cp = Math.cos(cam.pitch);
    eye = [
      cam.target[0] + cam.dist * cp * Math.sin(cam.yaw),
      cam.target[1] + cam.dist * Math.sin(cam.pitch),
      cam.target[2] + cam.dist * cp * Math.cos(cam.yaw),
    ];
    const aspect = cssW / Math.max(1, cssH);
    const proj = m4.perspective((opts.fov * Math.PI) / 180, aspect, 0.3, 3000);
    viewProj = m4.multiply(proj, m4.lookAt(eye, cam.target, [0, 1, 0]));
  }

  function bindAndDraw(o) {
    gl.bindBuffer(gl.ARRAY_BUFFER, o.pos);
    gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0);
    gl.bindBuffer(gl.ARRAY_BUFFER, o.nor);
    gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 0, 0);
    gl.drawArrays(gl.TRIANGLES, 0, o.count);
  }

  function visible(o) {
    return o.visible && (o.only !== "fire" || fx.fire > 0.003);
  }

  function draw(now) {
    raf = requestAnimationFrame(draw);
    const dt = last ? Math.min((now - last) / 1000, 0.05) : 0;
    last = now;
    time += dt;
    resize();
    if (!cssW || !cssH) return;
    fx.frost += (fx.frostTo - fx.frost) * Math.min(1, dt * 3.5);
    fx.fire += (fx.fireTo - fx.fire) * Math.min(1, dt * 5);
    updateCamera(now, dt);

    gl.viewport(0, 0, canvas.width, canvas.height);
    const bg = opts.background;
    gl.clearColor(bg ? bg[0] : 0, bg ? bg[1] : 0, bg ? bg[2] : 0, bg ? 1 : 0);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.DEPTH_TEST);
    gl.depthMask(true);
    gl.disable(gl.BLEND);
    gl.enableVertexAttribArray(0);
    gl.enableVertexAttribArray(1);

    gl.useProgram(solid.program);
    const u = solid.uniforms;
    gl.uniformMatrix4fv(u.uViewProj, false, viewProj);
    gl.uniform3fv(u.uCamPos, eye);
    gl.uniform1f(u.uTime, time);
    gl.uniform1f(u.uFrost, fx.frost);
    gl.uniform3fv(u.uFogColor, opts.fogColor);
    gl.uniform1f(u.uFogFar, opts.fogFar);
    for (const o of objects) {
      if (o.soft !== null || !visible(o)) continue;
      gl.uniformMatrix4fv(u.uModel, false, o.model);
      gl.uniformMatrix3fv(u.uNormalMat, false, o.normalMat);
      gl.uniform3fv(u.uColor, o.color);
      gl.uniform1f(u.uKind, o.kind);
      gl.uniform1f(u.uTiles, o.tiles ? 1 : 0);
      gl.uniform2fv(u.uFrostRange, o.frostRange ?? [1e5, 1e5 + 1]);
      gl.uniform3fv(u.uEmissive, o.emissive);
      bindAndDraw(o);
    }

    gl.useProgram(soft.program);
    const s = soft.uniforms;
    gl.uniformMatrix4fv(s.uViewProj, false, viewProj);
    gl.uniform3fv(s.uCamPos, eye);
    gl.uniform1f(s.uTime, time);
    gl.enable(gl.BLEND);
    gl.depthMask(false);
    for (const pass of [0, 2, 1]) {
      if (pass === 0) {
        gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      } else {
        gl.blendFuncSeparate(gl.ONE, gl.ONE, gl.ZERO, gl.ONE);
      }
      for (const o of objects) {
        if (o.soft !== pass || !visible(o)) continue;
        const alpha = o.only === "fire" ? o.alpha * fx.fire : o.alpha;
        if (alpha < 0.003) continue;
        gl.uniformMatrix4fv(s.uModel, false, o.model);
        gl.uniformMatrix3fv(s.uNormalMat, false, o.normalMat);
        gl.uniform1f(s.uSoft, pass);
        gl.uniform1f(s.uAlpha, alpha);
        gl.uniform1f(s.uLength, o.length);
        gl.uniform3fv(s.uColor, o.color);
        bindAndDraw(o);
      }
    }
    gl.depthMask(true);
    gl.disable(gl.BLEND);
    if (opts.onFrame) opts.onFrame(project);
  }

  function onDown(e) {
    drag.on = true;
    drag.x = e.clientX;
    drag.y = e.clientY;
    drag.moved = 0;
    drag.id = e.pointerId;
    fly = null;
    idleSince = performance.now();
    if (canvas.setPointerCapture) canvas.setPointerCapture(e.pointerId);
  }
  function onMove(e) {
    if (!drag.on || e.pointerId !== drag.id) return;
    const dx = e.clientX - drag.x;
    const dy = e.clientY - drag.y;
    drag.x = e.clientX;
    drag.y = e.clientY;
    drag.moved += Math.abs(dx) + Math.abs(dy);
    cam.yaw -= dx * 0.008;
    cam.pitch = clamp(cam.pitch + dy * 0.005, opts.minPitch, opts.maxPitch);
    idleSince = performance.now();
  }
  function onUp(e) {
    if (!drag.on || e.pointerId !== drag.id) return;
    drag.on = false;
    idleSince = performance.now();
    if (drag.moved < 8 && opts.onTap) {
      const rect = canvas.getBoundingClientRect();
      opts.onTap(pick(e.clientX - rect.left, e.clientY - rect.top));
    }
  }
  function onWheel(e) {
    e.preventDefault();
    cam.dist = clamp(cam.dist * Math.exp(e.deltaY * 0.0012), opts.minDist, opts.maxDist);
    idleSince = performance.now();
  }

  canvas.addEventListener("pointerdown", onDown);
  canvas.addEventListener("pointermove", onMove);
  canvas.addEventListener("pointerup", onUp);
  canvas.addEventListener("pointercancel", onUp);
  canvas.addEventListener("wheel", onWheel, { passive: false });
  raf = requestAnimationFrame(draw);

  function dispose() {
    cancelAnimationFrame(raf);
    canvas.removeEventListener("pointerdown", onDown);
    canvas.removeEventListener("pointermove", onMove);
    canvas.removeEventListener("pointerup", onUp);
    canvas.removeEventListener("pointercancel", onUp);
    canvas.removeEventListener("wheel", onWheel);
    for (const o of objects) {
      gl.deleteBuffer(o.pos);
      gl.deleteBuffer(o.nor);
    }
    objects.length = 0;
    gl.deleteProgram(solid.program);
    gl.deleteProgram(soft.program);
  }

  return { add, setModel, set, flyTo, project, dispose, camera: cam };
}
