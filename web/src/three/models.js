/**
 * Our vehicles and Starbase, built from simple shapes. Schematic, not to scale:
 * close enough to read as the real thing, simple enough to draw anywhere.
 */

import { m4 } from "./engine.js";
import { bake, box, disc, lathe, merge } from "./geometry.js";

const STEEL = [0.74, 0.78, 0.82];
const DARK = [0.12, 0.13, 0.15];
const HOT = [1, 0.42, 0.1];

/** The page's surface colour, so the site map melts into its card. */
export const SITE_BACKGROUND = [0.071, 0.086, 0.106];

const SHADOW = disc();

function bell(exit, length) {
  return lathe(
    [
      [exit, -length],
      [exit * 0.8, -length * 0.62],
      [exit * 0.56, -length * 0.28],
      [exit * 0.42, 0],
    ],
    18,
  );
}

function plume(radius, length) {
  return lathe(
    [
      [0.04, -length],
      [radius * 0.62, -length * 0.62],
      [radius * 1.12, -length * 0.25],
      [radius * 0.95, 0],
    ],
    24,
  );
}

function around(count, radius, offset = 0) {
  return Array.from({ length: count }, (_, i) => {
    const a = offset + (i / count) * Math.PI * 2;
    return [Math.cos(a) * radius, Math.sin(a) * radius];
  });
}

/** Starship upper stage: steel hull, heat-shield tiles on the windward side, four flaps. */
export function shipParts() {
  const nose = [];
  for (let k = 1; k <= 16; k++) {
    const t = k / 16;
    nose.push([Math.pow(1 - Math.pow(t, 1.8), 0.62), 7.6 + 3.6 * t]);
  }
  const hull = merge(
    lathe([[0, 0], [0.9, 0], [1, 0.16], [1, 7.6], ...nose], 64),
    bake(box(1.1, 2.6, 0.12), m4.translation(-1.55, 1.9, -0.32)),
    bake(box(1.1, 2.6, 0.12), m4.translation(1.55, 1.9, -0.32)),
    bake(box(0.75, 1.6, 0.1), m4.translation(-1.28, 8.75, -0.32)),
    bake(box(0.75, 1.6, 0.1), m4.translation(1.28, 8.75, -0.32)),
  );
  const bells = [];
  const nozzles = [];
  for (const [x, z] of around(3, 0.3, Math.PI / 6)) {
    bells.push(bake(bell(0.17, 0.5), m4.translation(x, 0, z)));
    nozzles.push({ at: [x, -0.5, z], radius: 0.17, length: 3.4 });
  }
  for (const [x, z] of around(6, 0.66)) {
    bells.push(bake(bell(0.26, 0.75), m4.translation(x, 0, z)));
    nozzles.push({ at: [x, -0.75, z], radius: 0.26, length: 2.6 });
  }
  return {
    hull,
    tiles: true,
    frostRange: [0.3, 7.3],
    height: 11.2,
    lift: 0.75,
    nozzles,
    extras: [{ geometry: merge(...bells), material: { kind: 1, color: DARK } }],
  };
}

/** Super Heavy: bare steel, a vented hot-staging ring, three grid fins, 33 engines. */
export function boosterParts() {
  const fins = [];
  for (let i = 0; i < 3; i++) {
    const a = Math.PI / 2 + (i / 3) * Math.PI * 2;
    fins.push(bake(box(1.25, 0.85, 0.14), m4.multiply(m4.rotationY(a), m4.translation(1.62, 14.5, 0))));
  }
  const bells = [];
  for (const [count, radius, exit] of [
    [3, 0.2, 0.13],
    [10, 0.52, 0.13],
    [20, 0.83, 0.115],
  ]) {
    for (const [x, z] of around(count, radius, count === 3 ? Math.PI / 6 : 0)) {
      bells.push(bake(bell(exit, 0.38), m4.translation(x, 0, z)));
    }
  }
  return {
    hull: lathe([[0, 0], [0.94, 0], [1, 0.2], [1, 15.2]], 64),
    tiles: false,
    frostRange: [0.3, 15],
    height: 16,
    lift: 0.38,
    nozzles: [{ at: [0, -0.38, 0], radius: 0.98, length: 7.5 }],
    extras: [
      { geometry: lathe([[1, 15.2], [1, 16], [0, 16]], 64), material: { kind: 4, color: [0.42, 0.45, 0.5] } },
      { geometry: merge(...fins), material: { kind: 4, color: [0.55, 0.58, 0.62] } },
      { geometry: merge(...bells), material: { kind: 1, color: DARK } },
    ],
  };
}

/**
 * Put a booster or ship into the scene, standing at `base` (a matrix).
 * Returns where it stands, how tall it is, and the points a tap can hit.
 */
export function addVehicle(renderer, kind, base = m4.identity(), { pickId = null, shadow = true } = {}) {
  const parts = kind === "booster" ? boosterParts() : shipParts();
  const model = m4.multiply(base, m4.translation(0, parts.lift, 0));
  const height = parts.height + parts.lift;
  const pickPoints = [0.15, 0.5, 0.85].map((f) => m4.apply(base, [0, height * f, 0]));
  renderer.add(parts.hull, {
    kind: 0,
    color: STEEL,
    tiles: parts.tiles,
    frostRange: parts.frostRange,
    model,
    pickId,
    pickPoints,
  });
  for (const extra of parts.extras) renderer.add(extra.geometry, { ...extra.material, model });
  for (const n of parts.nozzles) {
    renderer.add(plume(n.radius, n.length), {
      soft: 1,
      only: "fire",
      length: n.length,
      model: m4.multiply(model, m4.translation(n.at[0], n.at[1], n.at[2])),
    });
  }
  if (shadow) {
    renderer.add(SHADOW, {
      soft: 0,
      alpha: 0.6,
      model: m4.multiply(base, m4.multiply(m4.translation(0, 0.03, 0), m4.scaling(2.4))),
    });
  }
  return { base: m4.apply(base, [0, 0, 0]), height, top: m4.apply(base, [0, height, 0]), pickPoints };
}

/** A full stack: the ship sits on the booster's hot-staging ring. */
export function addStack(renderer) {
  const booster = addVehicle(renderer, "booster");
  addVehicle(renderer, "ship", m4.translation(0, booster.height - 0.75, 0), { shadow: false });
  return { height: booster.height + 11.2 };
}

/** Schematic map coordinates (0-1000 x 0-600, as stored on each location) to world x, z. */
export function siteToWorld(mapX, mapY) {
  return [(mapX - 500) / 9, (mapY - 300) / 9];
}

/**
 * Starbase: ground, beach, the Gulf, Highway 4, a building for each location
 * (bays, test stand, towers) and the vehicles standing at each one.
 * `locations` has the API's shape: {code, kind, map_x, map_y, vehicles: [serial]}.
 */
export function buildSite(renderer, locations) {
  const r = renderer;
  r.add(bake(box(132, 1, 110), m4.translation(-19, -0.5, 0)), { kind: 2, color: [0.075, 0.088, 0.105] });
  r.add(bake(box(5, 1, 110), m4.translation(49.5, -0.55, 0)), { kind: 1, color: [0.2, 0.19, 0.16] });
  r.add(bake(box(150, 1, 110), m4.translation(127, -0.8, 0)), { kind: 3, color: [0.05, 0.11, 0.16] });
  r.add(bake(box(132, 0.08, 2.6), m4.translation(-19, 0.04, -1.5)), { kind: 1, color: [0.16, 0.18, 0.21] });

  const anchors = new Map();
  const stands = new Map();
  for (const loc of locations) {
    if (loc.map_x == null || loc.map_y == null) continue;
    const [x, z] = siteToWorld(loc.map_x, loc.map_y);
    let labelY = 4;
    let stand = [x, 0, z];
    if (loc.kind === "production") {
      r.add(bake(box(10, 24, 9), m4.translation(x, 12, z)), { kind: 5, color: [0.42, 0.46, 0.5] });
      labelY = 25.5;
      stand = [x - 7, 0, z];
    } else if (loc.kind === "test") {
      r.add(bake(box(4.2, 2, 4.2), m4.translation(x, 1, z)), { kind: 1, color: [0.2, 0.22, 0.25] });
      for (const [dx, dz] of [
        [-6, 2.5],
        [-6, -1.5],
      ]) {
        const tank = lathe([[0, 0], [1.4, 0], [1.4, 6], [0, 6.6]], 24);
        r.add(bake(tank, m4.translation(x + dx, 0, z + dz)), { kind: 0, color: [0.62, 0.66, 0.7] });
      }
      labelY = 15;
      stand = [x, 2, z];
    } else if (loc.kind === "launch") {
      r.add(bake(box(5, 4, 5), m4.translation(x, 2, z)), { kind: 1, color: [0.2, 0.22, 0.25] });
      r.add(bake(box(3.6, 34, 3.6), m4.translation(x + 5.6, 17, z)), { kind: 4, color: [0.5, 0.54, 0.58] });
      for (const side of [-1, 1]) {
        r.add(bake(box(7, 0.6, 0.7), m4.translation(x + 2.4, 27, z + side * 1.5)), { kind: 1, color: [0.3, 0.33, 0.37] });
      }
      labelY = 37;
      stand = [x, 4, z];
    } else {
      r.add(bake(box(9, 0.4, 6), m4.translation(x, 0.2, z)), { kind: 1, color: [0.18, 0.2, 0.22] });
      labelY = 3;
      stand = [x, 0.4, z];
    }
    anchors.set(`place:${loc.code}`, [x, labelY, z]);
    stands.set(loc.code, stand);
  }

  const vehicles = new Map();
  for (const loc of locations) {
    const stand = stands.get(loc.code);
    if (!stand) continue;
    loc.vehicles.forEach((serial, i) => {
      const kind = serial.startsWith("B") ? "booster" : "ship";
      const base = m4.translation(stand[0] - i * 3, stand[1], stand[2] + i * 0.5);
      const v = addVehicle(r, kind, base, { pickId: serial });
      vehicles.set(serial, v);
      anchors.set(`vehicle:${serial}`, [v.top[0], v.top[1] + 1, v.top[2]]);
    });
  }

  const ring = r.add(disc(), { soft: 2, color: HOT, alpha: 0.9, visible: false });
  function select(serial) {
    const v = serial ? vehicles.get(serial) : null;
    ring.visible = Boolean(v);
    if (v) {
      r.setModel(ring, m4.multiply(m4.translation(v.base[0], v.base[1] + 0.06, v.base[2]), m4.scaling(2.5)));
    }
    return v;
  }
  return { anchors, vehicles, select };
}

/** Camera views for the site map. */
export const SITE_VIEWS = {
  overview: { target: [-2, 4, 0], yaw: -0.32, pitch: 0.55, dist: 150 },
  production: { target: [-4, 8, -6], yaw: -0.2, pitch: 0.38, dist: 62 },
  launch: { target: [36, 10, 0], yaw: -0.5, pitch: 0.32, dist: 72 },
  test: { target: [-38, 6, 3], yaw: 0.45, pitch: 0.3, dist: 42 },
};
