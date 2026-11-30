import type { TimePrecision } from "../api/types";

const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const two = (n: number) => String(n).padStart(2, "0");

/** A date in UTC, never shown more exactly than we know it. */
export function formatWhen(iso: string, precision: TimePrecision): string {
  const d = new Date(iso);
  const month = MONTHS[d.getUTCMonth()];
  const day = `${d.getUTCDate()} ${month} ${d.getUTCFullYear()}`;
  const hh = two(d.getUTCHours());
  switch (precision) {
    case "month":
      return `${month} ${d.getUTCFullYear()}`;
    case "day":
      return day;
    case "hour":
      return `${day} · ${hh}:xx UTC`;
    case "minute":
      return `${day} · ${hh}:${two(d.getUTCMinutes())} UTC`;
    case "second":
      return `${day} · ${hh}:${two(d.getUTCMinutes())}:${two(d.getUTCSeconds())} UTC`;
  }
}

export function shortDate(iso: string): string {
  const d = new Date(iso);
  return `${d.getUTCDate()} ${MONTHS[d.getUTCMonth()]}`;
}

export function timeAgo(iso: string, now: Date = new Date()): string {
  const days = Math.floor((now.getTime() - new Date(iso).getTime()) / 86_400_000);
  if (days < 0) return "upcoming";
  if (days === 0) return "today";
  if (days === 1) return "yesterday";
  if (days < 60) return `${days} days ago`;
  const months = Math.round(days / 30.44);
  if (months < 24) return `${months} months ago`;
  return `${Math.round(days / 365.25)} years ago`;
}

/** 5040 -> "1:24:00", for a moment in a livestream. */
export function streamOffset(seconds: number): string {
  const h = Math.floor(seconds / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  const s = seconds % 60;
  return h ? `${h}:${two(m)}:${two(s)}` : `${m}:${two(s)}`;
}

export function hostname(url: string): string {
  try {
    return new URL(url).hostname.replace(/^www\./, "");
  } catch {
    return url;
  }
}
