/**
 * Simple shapes for the 3D renderer. A geometry is { pos, nor }: flat lists of
 * triangle corners and their normals (3 numbers each), ready for WebGL.
 */

import { m4, normalMatrix } from "./engine.js";

/**
 * Spin a profile around the y axis, like a part on a lathe. The profile is a
 * list of [radius, y] points from bottom to top; radius 0 closes an end.
 */
export function lathe(profile, segments = 48) {
  const pos = [];
  const nor = [];
  for (let i = 0; i < profile.length - 1; i++) {
    const [r0, y0] = profile[i];
    const [r1, y1] = profile[i + 1];
    let nr = y1 - y0;
    let ny = r0 - r1;
    const length = Math.hypot(nr, ny) || 1;
    nr /= length;
    ny /= length;
    for (let j = 0; j < segments; j++) {
      const a0 = (j / segments) * Math.PI * 2;
      const a1 = ((j + 1) / segments) * Math.PI * 2;
      const c0 = Math.cos(a0);
      const s0 = Math.sin(a0);
      const c1 = Math.cos(a1);
      const s1 = Math.sin(a1);
      pos.push(r0 * c0, y0, r0 * s0, r0 * c1, y0, r0 * s1, r1 * c1, y1, r1 * s1);
      pos.push(r0 * c0, y0, r0 * s0, r1 * c1, y1, r1 * s1, r1 * c0, y1, r1 * s0);
      nor.push(nr * c0, ny, nr * s0, nr * c1, ny, nr * s1, nr * c1, ny, nr * s1);
      nor.push(nr * c0, ny, nr * s0, nr * c1, ny, nr * s1, nr * c0, ny, nr * s0);
    }
  }
  return { pos: new Float32Array(pos), nor: new Float32Array(nor) };
}

const FACES = [
  [[1, 0, 0], [[1, -1, -1], [1, 1, -1], [1, 1, 1], [1, -1, 1]]],
  [[-1, 0, 0], [[-1, -1, 1], [-1, 1, 1], [-1, 1, -1], [-1, -1, -1]]],
  [[0, 1, 0], [[-1, 1, -1], [-1, 1, 1], [1, 1, 1], [1, 1, -1]]],
  [[0, -1, 0], [[-1, -1, 1], [-1, -1, -1], [1, -1, -1], [1, -1, 1]]],
  [[0, 0, 1], [[-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]]],
  [[0, 0, -1], [[1, -1, -1], [-1, -1, -1], [-1, 1, -1], [1, 1, -1]]],
];

/** A box centred on the origin. */
export function box(sx, sy, sz) {
  const pos = [];
  const nor = [];
  for (const [normal, quad] of FACES) {
    for (const i of [0, 1, 2, 0, 2, 3]) {
      const q = quad[i];
      pos.push((q[0] * sx) / 2, (q[1] * sy) / 2, (q[2] * sz) / 2);
      nor.push(normal[0], normal[1], normal[2]);
    }
  }
  return { pos: new Float32Array(pos), nor: new Float32Array(nor) };
}

/** A flat disc of radius 1 at y = 0 (shadows and selection rings). */
export function disc(segments = 40) {
  return lathe([[0, 0], [1, 0]], segments);
}

/** Move, turn or scale a geometry for good, by a matrix. */
export function bake(geometry, matrix) {
  const pos = new Float32Array(geometry.pos.length);
  const nor = new Float32Array(geometry.nor.length);
  const n = normalMatrix(matrix);
  for (let i = 0; i < pos.length; i += 3) {
    const p = m4.apply(matrix, [geometry.pos[i], geometry.pos[i + 1], geometry.pos[i + 2]]);
    pos[i] = p[0];
    pos[i + 1] = p[1];
    pos[i + 2] = p[2];
    const x = geometry.nor[i];
    const y = geometry.nor[i + 1];
    const z = geometry.nor[i + 2];
    const nx = n[0] * x + n[3] * y + n[6] * z;
    const ny = n[1] * x + n[4] * y + n[7] * z;
    const nz = n[2] * x + n[5] * y + n[8] * z;
    const l = Math.hypot(nx, ny, nz) || 1;
    nor[i] = nx / l;
    nor[i + 1] = ny / l;
    nor[i + 2] = nz / l;
  }
  return { pos, nor };
}

/** Join several geometries into one (one draw call instead of many). */
export function merge(...geometries) {
  let size = 0;
  for (const g of geometries) size += g.pos.length;
  const pos = new Float32Array(size);
  const nor = new Float32Array(size);
  let offset = 0;
  for (const g of geometries) {
    pos.set(g.pos, offset);
    nor.set(g.nor, offset);
    offset += g.pos.length;
  }
  return { pos, nor };
}
