import { useState } from "react";
import { Link, useNavigate } from "react-router";
import { useSiteMap, useVehicles } from "../../api/hooks";
import type { MapLocation } from "../../api/types";
import { SiteModel } from "../../components/SiteModel";
import { StatusPill } from "../../components/StatusPill";
import { ErrorState, Loading } from "../../components/States";
import { EVENT_LABEL } from "../../domain/events";
import { timeAgo } from "../../domain/format";
import page from "../page.module.css";
import styles from "./StarbasePage.module.css";

/** Starbase in 3D: where each vehicle is right now. Tap one to see what it's up to. */
export function StarbasePage() {
  const { data, isPending, error } = useSiteMap("starbase");
  const vehicles = useVehicles();
  const [selected, setSelected] = useState<string | null>(null);
  const [flat, setFlat] = useState(false);

  if (isPending) return <Loading label="Loading the map" />;
  if (error) return <ErrorState error={error} />;
  const picked = vehicles.data?.find((v) => v.serial === selected);

  return (
    <>
      <header className={page.header}>
        <div>
          <p className="eyebrow">Starbase, Texas · schematic, not to scale</p>
          <h1 className={page.title}>Where everything is</h1>
        </div>
      </header>

      {flat ? (
        <FlatMap locations={data.locations} />
      ) : (
        <SiteModel
          locations={data.locations}
          selected={selected}
          onSelect={setSelected}
          onUnavailable={() => setFlat(true)}
        />
      )}

      {picked && (
        <aside className={styles.sheet} aria-live="polite">
          <div className={styles.sheetHead}>
            <span className={styles.sheetSerial}>{picked.serial}</span>
            <StatusPill status={picked.status} />
          </div>
          <p className={styles.sheetText}>
            {picked.last_event
              ? `${EVENT_LABEL[picked.last_event.type]} ${timeAgo(picked.last_event.occurred_at)}: ${picked.last_event.summary}`
              : "Nothing recorded yet."}
          </p>
          <Link to={`/vehicles/${picked.serial}`} className={styles.sheetLink}>
            Open its life story
          </Link>
        </aside>
      )}
      {/* TODO(you): animate a vehicle's move when a new rollout or rollback event arrives */}
    </>
  );
}

/** The 2D schematic, for browsers without WebGL. */
function FlatMap({ locations }: { locations: MapLocation[] }) {
  const navigate = useNavigate();
  const placed = locations.filter(
    (l): l is MapLocation & { map_x: number; map_y: number } => l.map_x != null && l.map_y != null,
  );
  return (
    <div className={styles.frame}>
      <svg viewBox="0 110 1000 430" className={styles.map} role="img" aria-label="Starbase site map">
        <path d="M930 0 C905 160 950 300 915 600 L1000 600 L1000 0 Z" className={styles.sea} />
        <path d="M930 0 C905 160 950 300 915 600" className={styles.coast} />
        <path d="M0 340 C180 330 300 310 470 305 S720 300 925 300" className={styles.road} />
        <text x="16" y="372" className={styles.roadLabel}>
          HWY 4 · BROWNSVILLE
        </text>
        {placed.map((loc) => (
          <g key={loc.code} transform={`translate(${loc.map_x} ${loc.map_y})`}>
            <circle r="9" className={styles.marker} data-kind={loc.kind} />
            <text y="-20" className={styles.label}>
              {loc.name}
            </text>
            {loc.vehicles.map((serial, i) => (
              <g
                key={serial}
                transform={`translate(-26 ${22 + i * 30})`}
                className={styles.chip}
                role="link"
                tabIndex={0}
                onClick={() => navigate(`/vehicles/${serial}`)}
                onKeyDown={(e) => e.key === "Enter" && navigate(`/vehicles/${serial}`)}
              >
                <rect width="52" height="24" rx="6" />
                <text x="26" y="17">
                  {serial}
                </text>
              </g>
            ))}
          </g>
        ))}
      </svg>
    </div>
  );
}
