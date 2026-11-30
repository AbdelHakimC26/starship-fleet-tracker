import { API_BASE } from "../config";
import type {
  Flight,
  Forecast,
  Signal,
  SiteMap,
  TimelineEvent,
  Vehicle,
  VehicleDetail,
} from "./types";

/** The API answered, but not with success (404 not found, 501 not built yet, ...). */
export class ApiError extends Error {
  readonly status: number;

  constructor(status: number, message: string) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

async function getJson<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, { headers: { Accept: "application/json" } });
  if (!response.ok) {
    let detail = response.statusText;
    try {
      const body: unknown = await response.json();
      if (body && typeof body === "object" && "detail" in body) {
        detail = String((body as { detail: unknown }).detail);
      }
    } catch {
      // not JSON: keep the status text
    }
    throw new ApiError(response.status, detail);
  }
  return (await response.json()) as T;
}

const part = encodeURIComponent;

/** Every read the web app makes. Writes (recording events) come with the admin form. */
export const api = {
  vehicles: () => getJson<Vehicle[]>("/vehicles"),
  vehicle: (serial: string) => getJson<VehicleDetail>(`/vehicles/${part(serial)}`),
  timeline: (serial: string) => getJson<TimelineEvent[]>(`/vehicles/${part(serial)}/timeline`),
  flights: () => getJson<Flight[]>("/flights"),
  flight: (num: number) => getJson<Flight>(`/flights/${num}`),
  forecast: (num: number) => getJson<Forecast>(`/flights/${num}/forecast`),
  siteMap: (site: string) => getJson<SiteMap>(`/sites/${part(site)}/map`),
  signals: () => getJson<Signal[]>("/signals"),
};
