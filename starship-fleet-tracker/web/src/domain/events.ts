import type { EventType, Outcome } from "../api/types";
import type { Tone } from "./status";

export const EVENT_LABEL: Record<EventType, string> = {
  spotted: "Spotted",
  stacking_complete: "Stacking complete",
  rollout: "Rollout",
  rollback: "Rollback",
  cryo_test: "Cryo test",
  spin_prime: "Spin prime",
  static_fire: "Static fire",
  stacked: "Stacked",
  destacked: "Destacked",
  launch: "Launch",
  catch: "Caught",
  splashdown: "Splashdown",
  lost: "Lost",
  retired: "Retired",
  scrapped: "Scrapped",
  note: "Note",
};

export function eventTone(type: EventType, outcome: Outcome): Tone {
  if (outcome === "failure" || type === "lost") return "bad";
  if (type === "catch") return "good";
  if (type === "cryo_test") return "cryo";
  if (type === "static_fire" || type === "launch" || type === "spin_prime") return "hot";
  if (type === "note") return "muted";
  return "steel";
}
