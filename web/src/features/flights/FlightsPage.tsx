import { Link } from "react-router";
import { useFlights } from "../../api/hooks";
import { ErrorState, Loading } from "../../components/States";
import { formatWhen } from "../../domain/format";
import page from "../page.module.css";
import styles from "./FlightsPage.module.css";

/** Every flight, newest first. A planned flight opens its readiness page. */
export function FlightsPage() {
  const { data: flights, isPending, error } = useFlights();
  if (isPending) return <Loading label="Loading flights" />;
  if (error) return <ErrorState error={error} />;

  return (
    <>
      <header className={page.header}>
        <div>
          <p className="eyebrow">Flights</p>
          <h1 className={page.title}>Flight log</h1>
        </div>
      </header>
      <ol className={styles.list}>
        {[...flights].reverse().map((f) => (
          <li key={f.number}>
            <Link
              to={`/flights/${f.number}`}
              className={styles.row}
              data-tone={f.status === "planned" ? "hot" : "steel"}
            >
              <span className={styles.number}>{f.number}</span>
              <span className={styles.pair}>
                {f.booster ?? "B?"} <span className={styles.plus}>+</span> {f.ship ?? "S?"}
              </span>
              <span className="mono">{f.pad ?? "—"}</span>
              <span className={`${styles.when} mono`}>
                {f.liftoff_at && f.liftoff_precision
                  ? formatWhen(f.liftoff_at, f.liftoff_precision)
                  : "Planned · see readiness"}
              </span>
            </Link>
          </li>
        ))}
      </ol>
    </>
  );
}
