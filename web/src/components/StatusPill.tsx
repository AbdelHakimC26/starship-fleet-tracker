import type { VehicleStatus } from "../api/types";
import { STATUS_LABEL, STATUS_TONE } from "../domain/status";
import styles from "./StatusPill.module.css";

export function StatusPill({ status }: { status: VehicleStatus }) {
  return (
    <span className={styles.pill} data-tone={STATUS_TONE[status]}>
      <span className={styles.dot} aria-hidden />
      {STATUS_LABEL[status]}
    </span>
  );
}
