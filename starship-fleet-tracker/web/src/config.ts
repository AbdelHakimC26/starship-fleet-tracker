/**
 * Working title, not the final name. To rename, change it here, in index.html and in
 * public/manifest.webmanifest.
 */
export const APP_NAME = "Fleet Tracker";

/** Where the API lives. In development Vite forwards /api to FastAPI (see vite.config.ts). */
export const API_BASE: string = import.meta.env.VITE_API_BASE ?? "/api";
