import { useEffect, useRef } from "react";
import type { MapLocation } from "../api/types";
import { createRenderer } from "../three/engine.js";
import { SITE_BACKGROUND, SITE_VIEWS, buildSite } from "../three/models.js";
import styles from "./SiteModel.module.css";

type Renderer = NonNullable<ReturnType<typeof createRenderer>>;
type Scene = ReturnType<typeof buildSite>;
type View = keyof typeof SITE_VIEWS;

const VIEWS: [View, string][] = [
  ["overview", "Overview"],
  ["production", "Bays"],
  ["test", "Massey's"],
  ["launch", "Pads"],
];

interface Props {
  locations: MapLocation[];
  selected: string | null;
  onSelect: (serial: string | null) => void;
  /** Called once if this browser can't do WebGL, so the page can show the flat map. */
  onUnavailable: () => void;
}

/** Starbase in 3D: drag to fly around, tap a vehicle (or its label) to pick it. */
export function SiteModel({ locations, selected, onSelect, onUnavailable }: Props) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const labels = useRef(new Map<string, HTMLElement>());
  const renderer = useRef<Renderer | null>(null);
  const scene = useRef<Scene | null>(null);
  const callbacks = useRef({ onSelect, onUnavailable });
  callbacks.current = { onSelect, onUnavailable };

  useEffect(() => {
    if (!canvas.current) return;
    let anchors = new Map<string, number[]>();
    const r = createRenderer(canvas.current, {
      background: SITE_BACKGROUND,
      fogColor: SITE_BACKGROUND,
      fogFar: 420,
      camera: SITE_VIEWS.overview,
      minDist: 25,
      maxDist: 260,
      minPitch: 0.12,
      maxPitch: 1.3,
      onTap: (id: string | null) => callbacks.current.onSelect(id),
      // Labels are plain HTML laid over the canvas; each frame moves them to
      // where their point in the 3D scene lands on screen.
      onFrame: (project: (p: number[]) => number[] | null) => {
        for (const [key, element] of labels.current) {
          const anchor = anchors.get(key);
          const at = anchor ? project(anchor) : null;
          if (!at) {
            element.style.visibility = "hidden";
            continue;
          }
          element.style.visibility = "visible";
          element.style.transform = `translate(${at[0].toFixed(1)}px, ${at[1].toFixed(1)}px) translate(-50%, -100%)`;
        }
      },
    });
    if (!r) {
      callbacks.current.onUnavailable();
      return;
    }
    const built = buildSite(r, locations);
    anchors = built.anchors;
    renderer.current = r;
    scene.current = built;
    return () => {
      r.dispose();
      renderer.current = null;
      scene.current = null;
    };
  }, [locations]);

  useEffect(() => {
    const vehicle = scene.current?.select(selected);
    if (vehicle && renderer.current) {
      const [x, y, z] = vehicle.base;
      renderer.current.flyTo({ target: [x, y + vehicle.height * 0.45, z], dist: 48, pitch: 0.3 });
    }
  }, [selected]);

  function register(key: string, element: HTMLElement | null) {
    if (element) labels.current.set(key, element);
    else labels.current.delete(key);
  }

  const placed = locations.filter((l) => l.map_x != null && l.map_y != null);
  return (
    <div className={styles.wrap}>
      <canvas ref={canvas} className={styles.canvas} role="img" aria-label="3D map of Starbase" />
      <div className={styles.labels}>
        {placed.map((l) => (
          <span key={l.code} ref={(el) => register(`place:${l.code}`, el)} className={styles.place}>
            {l.name}
          </span>
        ))}
        {placed.flatMap((l) =>
          l.vehicles.map((serial) => (
            <button
              key={serial}
              type="button"
              ref={(el) => register(`vehicle:${serial}`, el)}
              className={styles.chip}
              aria-pressed={selected === serial}
              onClick={() => onSelect(selected === serial ? null : serial)}
            >
              {serial}
            </button>
          )),
        )}
      </div>
      <div className={styles.views} role="group" aria-label="Camera">
        {VIEWS.map(([id, label]) => (
          <button
            key={id}
            type="button"
            className={styles.view}
            onClick={() => {
              onSelect(null);
              renderer.current?.flyTo(SITE_VIEWS[id]);
            }}
          >
            {label}
          </button>
        ))}
      </div>
      <p className={styles.hint}>Drag to look around</p>
    </div>
  );
}
