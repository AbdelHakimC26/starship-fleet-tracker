import { useState } from "react";
import { useVehicles } from "../../api/hooks";
import type { VehicleKind } from "../../api/types";
import { ErrorState, Loading } from "../../components/States";
import { VehicleCard } from "../../components/VehicleCard";
import { LANES } from "../../domain/status";
import page from "../page.module.css";

const FILTERS: { label: string; kind: VehicleKind | null }[] = [
  { label: "All", kind: null },
  { label: "Boosters", kind: "booster" },
  { label: "Ships", kind: "ship" },
];

/** The fleet board: every vehicle, grouped by where it is in its life. */
export function FleetPage() {
  const { data: vehicles, isPending, error } = useVehicles();
  const [kind, setKind] = useState<VehicleKind | null>(null);

  if (isPending) return <Loading label="Loading the fleet" />;
  if (error) return <ErrorState error={error} />;

  const shown = vehicles.filter((v) => kind === null || v.kind === kind);

  return (
    <>
      <header className={page.header}>
        <div>
          <p className="eyebrow">Fleet board</p>
          <h1 className={page.title}>Every vehicle, by serial</h1>
        </div>
        <div className={page.segmented} role="group" aria-label="Show">
          {FILTERS.map((f) => (
            <button
              key={f.label}
              type="button"
              className={page.segment}
              aria-pressed={kind === f.kind}
              onClick={() => setKind(f.kind)}
            >
              {f.label}
            </button>
          ))}
        </div>
      </header>

      {LANES.map((lane) => {
        const inLane = shown.filter((v) => lane.statuses.includes(v.status));
        if (inLane.length === 0) return null;
        return (
          <section key={lane.id} className={page.section} aria-labelledby={`lane-${lane.id}`}>
            <h2 id={`lane-${lane.id}`} className={page.sectionTitle}>
              {lane.title} <span className={page.count}>{inLane.length}</span>
            </h2>
            <div className={page.grid}>
              {inLane.map((v) => (
                <VehicleCard key={v.serial} vehicle={v} />
              ))}
            </div>
          </section>
        );
      })}
    </>
  );
}
