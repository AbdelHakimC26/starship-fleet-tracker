// What the API sends back. Mirrors backend/app/schemas: keep the two in sync.
// Later you can generate this file from http://127.0.0.1:8000/openapi.json
// with the openapi-typescript package instead of writing it by hand.

export type VehicleKind = "booster" | "ship";

export type VehicleStatus =
  | "unknown"
  | "in_production"
  | "testing"
  | "on_pad"
  | "flown"
  | "recovered"
  | "expended"
  | "lost"
  | "retired"
  | "scrapped";

export type EventType =
  | "spotted"
  | "stacking_complete"
  | "rollout"
  | "rollback"
  | "cryo_test"
  | "spin_prime"
  | "static_fire"
  | "stacked"
  | "destacked"
  | "launch"
  | "catch"
  | "splashdown"
  | "lost"
  | "retired"
  | "scrapped"
  | "note";

export type TimePrecision = "second" | "minute" | "hour" | "day" | "month";
export type Outcome = "success" | "partial" | "failure" | "aborted" | "unknown";
export type SourceKind = "official" | "notice" | "stream" | "photo" | "article" | "database" | "social";
export type LocationKind = "production" | "test" | "launch" | "storage" | "other";
export type SignalKind =
  | "road_delay"
  | "beach_closure"
  | "airspace"
  | "maritime"
  | "license"
  | "net_date"
  | "other";

export interface LastEvent {
  type: EventType;
  occurred_at: string;
  summary: string;
}

export interface Vehicle {
  serial: string;
  kind: VehicleKind;
  version: string | null;
  status: VehicleStatus;
  location: string | null;
  first_seen_at: string | null;
  flights: number;
  static_fires: number;
  cryo_tests: number;
  last_event: LastEvent | null;
  warnings: string[];
}

export interface VehicleDetail extends Vehicle {
  aliases: string[];
  notes: string | null;
}

export interface Source {
  url: string;
  kind: SourceKind;
  publisher: string | null;
  title: string | null;
  media_offset_s: number | null;
  note: string | null;
}

export interface TimelineEvent {
  id: number;
  type: EventType;
  occurred_at: string;
  precision: TimePrecision;
  outcome: Outcome;
  summary: string;
  details: Record<string, unknown>;
  location: string | null;
  flight: number | null;
  vehicles: string[];
  sources: Source[];
}

export interface Flight {
  number: number;
  status: "planned" | "flown";
  booster: string | null;
  ship: string | null;
  pad: string | null;
  net: string | null;
  liftoff_at: string | null;
  liftoff_precision: TimePrecision | null;
  notes: string | null;
}

export interface Forecast {
  flight: number;
  model: string;
  model_version: string;
  as_of: string;
  generated_at: string;
  window_start: string;
  most_likely: string;
  window_end: string;
  confidence: number;
  blockers: string[];
}

export interface MapLocation {
  code: string;
  name: string;
  kind: LocationKind;
  map_x: number | null;
  map_y: number | null;
  vehicles: string[];
}

export interface SiteMap {
  site: string;
  locations: MapLocation[];
}

export interface Signal {
  kind: SignalKind;
  title: string;
  published_at: string;
  starts_at: string | null;
  ends_at: string | null;
  status: "active" | "canceled" | "expired";
  url: string | null;
  flight: number | null;
}
