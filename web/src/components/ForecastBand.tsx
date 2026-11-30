import { shortDate } from "../domain/format";
import styles from "./ForecastBand.module.css";

interface Props {
  asOf: string;
  windowStart: string;
  mostLikely: string;
  windowEnd: string;
  confidence: number;
}

const W = 600;
const H = 110;
const BASE = 86; // y of the date axis
const PEAK = 14;

/** The launch window as a hill: wide where it's uncertain, peaking at the best guess. */
export function ForecastBand({ asOf, windowStart, mostLikely, windowEnd, confidence }: Props) {
  const [t0, ts, tm, te] = [asOf, windowStart, mostLikely, windowEnd].map((iso) =>
    new Date(iso).getTime(),
  );
  const span = Math.max(te - t0, 86_400_000) * 1.15;
  const x = (t: number) => 24 + ((t - t0) / span) * (W - 48);
  const [x0, xs, xm, xe] = [t0, ts, tm, te].map(x);
  const hill =
    `M${xs},${BASE} C${xs + (xm - xs) * 0.6},${BASE} ${xm - (xm - xs) * 0.4},${PEAK} ${xm},${PEAK} ` +
    `C${xm + (xe - xm) * 0.4},${PEAK} ${xe - (xe - xm) * 0.6},${BASE} ${xe},${BASE} Z`;

  return (
    <figure className={styles.band}>
      <svg viewBox={`0 0 ${W} ${H}`} aria-hidden className={styles.chart}>
        <defs>
          <linearGradient id="hill" x1="0" x2="0" y1="0" y2="1">
            <stop offset="0" stopColor="var(--hot)" stopOpacity="0.55" />
            <stop offset="1" stopColor="var(--hot)" stopOpacity="0.04" />
          </linearGradient>
        </defs>
        <line x1={24} x2={W - 24} y1={BASE} y2={BASE} className={styles.axis} />
        <path d={hill} fill="url(#hill)" />
        <line x1={xm} x2={xm} y1={PEAK - 6} y2={BASE + 8} className={styles.needle} />
        <line x1={x0} x2={x0} y1={PEAK} y2={BASE + 8} className={styles.today} />
      </svg>
      <figcaption className={styles.caption}>
        <span>
          <span className="eyebrow">Today</span>
          {shortDate(asOf)}
        </span>
        <span>
          <span className="eyebrow">Earliest</span>
          {shortDate(windowStart)}
        </span>
        <span className={styles.best}>
          <span className="eyebrow">Most likely</span>
          {shortDate(mostLikely)}
        </span>
        <span>
          <span className="eyebrow">Latest</span>
          {shortDate(windowEnd)}
        </span>
        <span>
          <span className="eyebrow">Confidence</span>
          {Math.round(confidence * 100)}%
        </span>
      </figcaption>
    </figure>
  );
}
