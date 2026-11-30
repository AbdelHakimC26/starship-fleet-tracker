// One hook per API read. Components call these and get { data, isPending, error },
// with caching, de-duplication and refetching handled by TanStack Query.
import { useQuery } from "@tanstack/react-query";
import { api } from "./client";

export const useVehicles = () => useQuery({ queryKey: ["vehicles"], queryFn: api.vehicles });

export const useVehicle = (serial: string) =>
  useQuery({ queryKey: ["vehicle", serial], queryFn: () => api.vehicle(serial) });

export const useTimeline = (serial: string) =>
  useQuery({ queryKey: ["timeline", serial], queryFn: () => api.timeline(serial) });

export const useFlights = () => useQuery({ queryKey: ["flights"], queryFn: api.flights });

export const useFlight = (num: number) =>
  useQuery({ queryKey: ["flight", num], queryFn: () => api.flight(num) });

export const useForecast = (num: number) =>
  useQuery({ queryKey: ["forecast", num], queryFn: () => api.forecast(num) });

export const useSiteMap = (site: string) =>
  useQuery({ queryKey: ["site", site], queryFn: () => api.siteMap(site) });
