import { useState } from "react";
import { useParams } from "react-router";
import { useTimeline, useVehicle } from "../../api/hooks";
import type { EventType } from "../../api/types";
import { StackMeter } from "../../components/StackMeter";
import { StatusPill } from "../../components/StatusPill";
import { EmptyState, ErrorState, Loading } from "../../components/States";
import { Timeline } from "../../components/Timeline";
import { type ModelMode, VehicleModel } from "../../components/VehicleModel";
import { shortDate } from "../../domain/format";
import page from "../page.module.css";
import styles from "./VehiclePage.module.css";

const MODES: { id: ModelMode; label: string }[] = [
  { id: "steel", label: "Steel" },
  { id: "cryo", label: "Cryo test" },
  { id: "fire", label: "Static fire" },
];

/** Show the model the way the vehicle was last seen: frosted after a cryo test, firing after a static fire. */
function modeFor(type: EventType | undefined): ModelMode {
  if (type === "cryo_test") return "cryo";
  if (type === "static_fire") return "fire";
  return "steel";
}

/** One vehicle's life story: where it is now, what it has done, and how we know. */
export function VehiclePage() {
  const { serial = "" } = useParams();
  const vehicle = useVehicle(serial);
  const timeline = useTimeline(serial);
  const [mode, setMode] = useState<ModelMode | null>(null);
  const [has3d, setHas3d] = useState(true);

  if (vehicle.isPending) return <Loading label={`Loading ${serial}`} />;
  if (vehicle.error) return <ErrorState error={vehicle.error} />;
  const v = vehicle.data;
  const shown = mode ?? modeFor(v.last_event?.type);

  const stats = [
    { label: "Flights", value: v.flights },
    { label: "Static fires", value: v.static_fires },
    { label: "Cryo tests", value: v.cryo_tests },
    { label: "First seen", value: v.first_seen_at ? shortDate(v.first_seen_at) : "—" },
  ];

  return (
    <>
      <div className={styles.top}>
        <header className={styles.hero}>
          <StackMeter vehicle={v} size="l" />
          <div className={styles.heroText}>
            <p className="eyebrow">
              {v.kind === "booster" ? "Super Heavy booster" : "Starship upper stage"}
              {v.version && ` · ${v.version}`}
            </p>
            <h1 className={styles.serial}>{v.serial}</h1>
            <div className={styles.row}>
              <StatusPill status={v.status} />
              {v.location && <span className={`${styles.where} mono`}>at {v.location}</span>}
            </div>
          </div>
        </header>

        {has3d && (
          <figure className={styles.stage}>
            <VehicleModel
              kind={v.kind}
              mode={shown}
              label={`3D model of ${v.serial}. Drag to turn it.`}
              onUnavailable={() => setHas3d(false)}
            />
            <div className={styles.modes} role="group" aria-label="Show the model">
              {MODES.map((m) => (
                <button
                  key={m.id}
                  type="button"
                  className={styles.mode}
                  aria-pressed={shown === m.id}
                  onClick={() => setMode(m.id)}
                >
                  {m.label}
                </button>
              ))}
            </div>
          </figure>
        )}
      </div>

      <dl className={styles.stats}>
        {stats.map((s) => (
          <div key={s.label} className={styles.stat}>
            <dt className="eyebrow">{s.label}</dt>
            <dd className={styles.statValue}>{s.value}</dd>
          </div>
        ))}
      </dl>

      {v.warnings.length > 0 && (
        <div className={page.todo} role="note">
          <strong>Data warnings.</strong> {v.warnings.join(" · ")}
        </div>
      )}

      <section className={page.section}>
        <h2 className={page.sectionTitle}>Life story</h2>
        {timeline.isPending && <Loading />}
        {timeline.error && <ErrorState error={timeline.error} />}
        {timeline.data &&
          (timeline.data.length ? (
            <Timeline events={timeline.data} />
          ) : (
            <EmptyState title="No events recorded yet">
              Record the first one from the Admin page, with a source.
            </EmptyState>
          ))}
      </section>
    </>
  );
}
