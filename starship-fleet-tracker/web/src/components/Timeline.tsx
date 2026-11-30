import type { TimelineEvent } from "../api/types";
import { EVENT_LABEL, eventTone } from "../domain/events";
import { formatWhen, hostname, streamOffset } from "../domain/format";
import { EventGlyph } from "./EventGlyph";
import styles from "./Timeline.module.css";

/** A vehicle's life story, newest first. Every entry shows where we know it from. */
export function Timeline({ events }: { events: TimelineEvent[] }) {
  const newestFirst = [...events].reverse();
  return (
    <ol className={styles.timeline}>
      {newestFirst.map((event) => (
        <li key={event.id} className={styles.item} data-tone={eventTone(event.type, event.outcome)}>
          <span className={styles.node}>
            <EventGlyph type={event.type} />
          </span>
          <div className={styles.content}>
            <p className={`${styles.when} mono`}>{formatWhen(event.occurred_at, event.precision)}</p>
            <h3 className={styles.title}>
              {EVENT_LABEL[event.type]}
              {event.flight != null && <span className={styles.flight}>Flight {event.flight}</span>}
            </h3>
            <p className={styles.summary}>{event.summary}</p>
            <ul className={styles.sources} aria-label="Sources">
              {event.sources.map((source) => (
                <li key={source.url}>
                  <a href={source.url} target="_blank" rel="noreferrer" className={styles.source}>
                    {source.publisher ?? hostname(source.url)}
                    {source.media_offset_s != null && (
                      <span className="mono"> ▶ {streamOffset(source.media_offset_s)}</span>
                    )}
                  </a>
                </li>
              ))}
            </ul>
          </div>
        </li>
      ))}
    </ol>
  );
}
