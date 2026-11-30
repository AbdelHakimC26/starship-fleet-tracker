import type { ReactNode } from "react";
import type { EventType } from "../api/types";

/** A small line icon per event type, drawn in the current text colour. */
export function EventGlyph({ type, size = 16 }: { type: EventType; size?: number }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 16 16"
      fill="none"
      stroke="currentColor"
      strokeWidth={1.6}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden
    >
      {PATHS[type]}
    </svg>
  );
}

const PATHS: Record<EventType, ReactNode> = {
  spotted: (
    <>
      <circle cx="8" cy="8" r="5.5" />
      <circle cx="8" cy="8" r="1.5" fill="currentColor" />
    </>
  ),
  stacking_complete: <path d="M4 4h8M4 8h8M4 12h8" />,
  rollout: <path d="M2 8h11M9 4l4 4-4 4" />,
  rollback: <path d="M14 8H3M7 4 3 8l4 4" />,
  cryo_test: <path d="M8 1.5v13M2.4 4.8l11.2 6.4M2.4 11.2l11.2-6.4" />,
  spin_prime: <path d="M13 8a5 5 0 1 1-1.5-3.6M13 2.5v2.5h-2.5" />,
  static_fire: <path d="M8 1.5v4M8 10.5v4M1.5 8h4M10.5 8h4M3.4 3.4l2.4 2.4M10.2 10.2l2.4 2.4M3.4 12.6l2.4-2.4M10.2 5.8l2.4-2.4" />,
  stacked: (
    <>
      <rect x="5" y="1.5" width="6" height="5" rx="1" />
      <rect x="5" y="9.5" width="6" height="5" rx="1" />
    </>
  ),
  destacked: (
    <>
      <rect x="1.5" y="5" width="5" height="6" rx="1" />
      <rect x="9.5" y="5" width="5" height="6" rx="1" />
    </>
  ),
  launch: <path d="M8 1.5 12.5 13H3.5L8 1.5Z" />,
  catch: (
    <>
      <path d="M3.5 1.5v13M12.5 1.5v13" />
      <path d="M3.5 7h3M12.5 7h-3" />
    </>
  ),
  splashdown: <path d="M1.5 10c1.6-1.6 3.2-1.6 4.4 0s2.8 1.6 4.2 0 2.8-1.6 4.4 0M8 1.5v5" />,
  lost: <path d="M3 3l10 10M13 3 3 13" />,
  retired: <rect x="3" y="3" width="10" height="10" rx="1.5" />,
  scrapped: (
    <>
      <rect x="3" y="3" width="10" height="10" rx="1.5" />
      <path d="M3 13 13 3" />
    </>
  ),
  note: <circle cx="8" cy="8" r="2.5" fill="currentColor" />,
};
