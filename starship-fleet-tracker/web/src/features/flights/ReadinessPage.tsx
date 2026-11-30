import { Link, useParams } from "react-router";
import { ApiError } from "../../api/client";
import { useFlight, useForecast } from "../../api/hooks";
import { ForecastBand } from "../../components/ForecastBand";
import { ErrorState, Loading } from "../../components/States";
import { formatWhen } from "../../domain/format";
import page from "../page.module.css";

/** One flight. For a planned flight: when will it most likely launch, and what's missing? */
export function ReadinessPage() {
  const num = Number(useParams().number);
  const flight = useFlight(num);
  const forecast = useForecast(num);

  if (flight.isPending) return <Loading label={`Loading flight ${num}`} />;
  if (flight.error) return <ErrorState error={flight.error} />;
  const f = flight.data;
  const noForecastYet = forecast.error instanceof ApiError && forecast.error.status === 404;

  return (
    <>
      <header className={page.header}>
        <div>
          <p className="eyebrow">
            Flight {f.number} · {f.pad ?? "pad not announced"}
          </p>
          <h1 className={page.title}>
            {f.booster ? <Link className={page.titleLink} to={`/vehicles/${f.booster}`}>
                {f.booster}
              </Link> : "B?"} +{" "}
            {f.ship ? <Link className={page.titleLink} to={`/vehicles/${f.ship}`}>
                {f.ship}
              </Link> : "S?"}
          </h1>
          {f.notes && <p className={page.lede}>{f.notes}</p>}
        </div>
      </header>

      {f.status === "flown" && f.liftoff_at && f.liftoff_precision ? (
        <p className="mono">Lifted off {formatWhen(f.liftoff_at, f.liftoff_precision)}</p>
      ) : (
        <section>
          <h2 className={page.sectionTitle}>Readiness</h2>
          {forecast.isPending && <Loading label="Loading the forecast" />}
          {forecast.data && (
            <ForecastBand
              asOf={forecast.data.as_of}
              windowStart={forecast.data.window_start}
              mostLikely={forecast.data.most_likely}
              windowEnd={forecast.data.window_end}
              confidence={forecast.data.confidence}
            />
          )}
          {noForecastYet && (
            <div className={page.todo}>
              No forecast yet. Build the forecaster in{" "}
              <code>backend/app/domain/forecaster/baseline.py</code> (its tests are waiting in{" "}
              <code>tests/test_forecaster_kata.py</code>), then run it with{" "}
              <code>POST /api/flights/{f.number}/forecast</code>.
            </div>
          )}
          {forecast.error && !noForecastYet && <ErrorState error={forecast.error} />}
          {/* TODO(you): milestone checklist (blockers) and the latest signals for this flight */}
        </section>
      )}
    </>
  );
}
