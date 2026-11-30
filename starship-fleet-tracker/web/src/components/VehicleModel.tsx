import { useEffect, useRef } from "react";
import type { VehicleKind } from "../api/types";
import { createRenderer } from "../three/engine.js";
import { addVehicle } from "../three/models.js";
import styles from "./VehicleModel.module.css";

export type ModelMode = "steel" | "cryo" | "fire";
type Renderer = NonNullable<ReturnType<typeof createRenderer>>;

interface Props {
  kind: VehicleKind;
  mode: ModelMode;
  label: string;
  /** Called once if this browser can't do WebGL, so the page can hide the 3D stage. */
  onUnavailable?: () => void;
}

const CAMERAS = {
  ship: { target: [0, 5.6, 0], yaw: 0.75, pitch: 0.1, dist: 25 },
  booster: { target: [0, 8.4, 0], yaw: 0.75, pitch: 0.1, dist: 35 },
};

/** A booster or ship in 3D. Turns slowly on its own; drag to turn it yourself. */
export function VehicleModel({ kind, mode, label, onUnavailable }: Props) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const renderer = useRef<Renderer | null>(null);
  const unavailable = useRef(onUnavailable);
  unavailable.current = onUnavailable;

  useEffect(() => {
    if (!canvas.current) return;
    const r = createRenderer(canvas.current, {
      camera: CAMERAS[kind],
      autoRotate: 0.3,
      minDist: kind === "ship" ? 12 : 16,
      maxDist: kind === "ship" ? 45 : 60,
      minPitch: -0.35,
      maxPitch: 1.2,
    });
    if (!r) {
      unavailable.current?.();
      return;
    }
    addVehicle(r, kind);
    renderer.current = r;
    return () => {
      r.dispose();
      renderer.current = null;
    };
  }, [kind]);

  useEffect(() => {
    renderer.current?.set({ frost: mode === "cryo" ? 1 : 0, fire: mode === "fire" ? 1 : 0 });
  }, [mode, kind]);

  return <canvas ref={canvas} className={styles.canvas} role="img" aria-label={label} />;
}
