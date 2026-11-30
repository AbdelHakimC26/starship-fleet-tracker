import { Link } from "react-router";
import type { Vehicle } from "../api/types";
import { EVENT_LABEL } from "../domain/events";
import { timeAgo } from "../domain/format";
import { StackMeter } from "./StackMeter";
import { StatusPill } from "./StatusPill";
import styles from "./VehicleCard.module.css";

export function VehicleCard({ vehicle }: { vehicle: Vehicle }) {
  const last = vehicle.last_event;
  return (
    <Link to={`/vehicles/${vehicle.serial}`} className={styles.card}>
      <StackMeter vehicle={vehicle} />
      <div className={styles.body}>
        <div className={styles.head}>
          <span className={styles.serial}>{vehicle.serial}</span>
          <span className={styles.meta}>
            {vehicle.kind === "booster" ? "Super Heavy" : "Ship"}
            {vehicle.version && ` · ${vehicle.version}`}
          </span>
        </div>
        <StatusPill status={vehicle.status} />
        <p className={styles.last}>
          {last ? (
            <>
              <span className={styles.lastType}>{EVENT_LABEL[last.type]}</span> ·{" "}
              {timeAgo(last.occurred_at)}
            </>
          ) : (
            "Nothing recorded yet"
          )}
        </p>
        {(vehicle.location || vehicle.warnings.length > 0) && (
          <div className={styles.foot}>
            {vehicle.location && <span className={styles.chip}>{vehicle.location}</span>}
            {vehicle.warnings.length > 0 && (
              <span className={styles.warn} title={vehicle.warnings.join("\n")}>
                {vehicle.warnings.length} data warning{vehicle.warnings.length > 1 && "s"}
              </span>
            )}
          </div>
        )}
      </div>
    </Link>
  );
}
