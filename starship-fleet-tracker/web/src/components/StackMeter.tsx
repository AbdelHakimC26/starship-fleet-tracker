import type { Vehicle } from "../api/types";
import { type StackStep, stackMeter } from "../domain/status";
import styles from "./StackMeter.module.css";

const TOP_TO_BOTTOM: StackStep[] = ["back", "flown", "fired", "cryo", "built"];
const STEP_LABEL: Record<StackStep, string> = {
  built: "Built",
  cryo: "Cryo tested",
  fired: "Static fired",
  flown: "Flown",
  back: "Outcome",
};

/** The app's signature: five rings, stacked like the vehicle, filled as it progresses. */
export function StackMeter({ vehicle, size = "s" }: { vehicle: Vehicle; size?: "s" | "l" }) {
  const meter = stackMeter(vehicle);
  const reached = TOP_TO_BOTTOM.filter((step) => meter[step] !== "empty").map((s) => STEP_LABEL[s]);
  return (
    <div
      className={styles.meter}
      data-size={size}
      role="img"
      aria-label={reached.length ? `Reached: ${reached.reverse().join(", ")}` : "Nothing recorded"}
    >
      {TOP_TO_BOTTOM.map((step) => (
        <span key={step} className={styles.ring} data-state={meter[step]} title={STEP_LABEL[step]} />
      ))}
    </div>
  );
}
