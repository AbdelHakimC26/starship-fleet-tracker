import type { Vehicle, VehicleStatus } from "../api/types";

export const STATUS_LABEL: Record<VehicleStatus, string> = {
  unknown: "No data yet",
  in_production: "In production",
  testing: "Testing",
  on_pad: "On the pad",
  flown: "Flown",
  recovered: "Recovered",
  expended: "Expended",
  lost: "Lost",
  retired: "Retired",
  scrapped: "Scrapped",
};

/** Colour families. Orange ("hot") is the one strong accent: it means "this is live". */
export type Tone = "hot" | "cryo" | "good" | "bad" | "steel" | "muted";

export const STATUS_TONE: Record<VehicleStatus, Tone> = {
  unknown: "muted",
  in_production: "steel",
  testing: "cryo",
  on_pad: "hot",
  flown: "steel",
  recovered: "good",
  expended: "muted",
  lost: "bad",
  retired: "muted",
  scrapped: "muted",
};

/** Fleet board lanes, most active first. */
export const LANES: { id: string; title: string; statuses: VehicleStatus[] }[] = [
  { id: "pad", title: "At the pad", statuses: ["on_pad"] },
  { id: "testing", title: "Testing", statuses: ["testing"] },
  { id: "production", title: "In production", statuses: ["in_production"] },
  { id: "unknown", title: "No data yet", statuses: ["unknown"] },
  { id: "flown", title: "Flown", statuses: ["flown", "recovered"] },
  { id: "gone", title: "Gone", statuses: ["expended", "lost", "retired", "scrapped"] },
];

export type StackStep = "built" | "cryo" | "fired" | "flown" | "back";
export type StepState = "done" | "now" | "good" | "bad" | "spent" | "empty";

const ACTIVE: VehicleStatus[] = ["in_production", "testing", "on_pad"];

/**
 * The stack meter: five rings, bottom to top, for how far a vehicle got.
 * A gap (e.g. flown with no cryo test recorded) is real information: data still missing.
 */
export function stackMeter(v: Vehicle): Record<StackStep, StepState> {
  const reached: Record<StackStep, boolean> = {
    built: v.status !== "unknown",
    cryo: v.cryo_tests > 0,
    fired: v.static_fires > 0,
    flown: v.flights > 0,
    back: ["recovered", "expended", "lost"].includes(v.status),
  };
  const steps: StackStep[] = ["built", "cryo", "fired", "flown", "back"];
  const top = [...steps].reverse().find((s) => reached[s]);
  const result = {} as Record<StackStep, StepState>;
  for (const step of steps) {
    if (!reached[step]) result[step] = "empty";
    else if (step === "back")
      result[step] = v.status === "recovered" ? "good" : v.status === "lost" ? "bad" : "spent";
    else if (step === top && ACTIVE.includes(v.status)) result[step] = "now";
    else result[step] = "done";
  }
  return result;
}
