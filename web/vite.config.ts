import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    // while developing, every /api request gets sent to the FastAPI backend
    proxy: { "/api": "http://127.0.0.1:8000" },
  },
});
