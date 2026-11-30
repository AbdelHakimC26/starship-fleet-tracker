import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { RouterProvider } from "react-router/dom";
import { ApiError } from "./api/client";
import { router } from "./app/router";
// Fonts are self-hosted from npm packages (no requests to Google).
import "@fontsource/big-shoulders/700.css";
import "@fontsource/big-shoulders/800.css";
import "@fontsource/big-shoulders-stencil/800.css";
import "@fontsource/ibm-plex-mono/400.css";
import "@fontsource/ibm-plex-mono/500.css";
import "@fontsource/ibm-plex-sans/400.css";
import "@fontsource/ibm-plex-sans/500.css";
import "@fontsource/ibm-plex-sans/600.css";
import "./design/tokens.css";
import "./design/global.css";

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 60_000, // the fleet doesn't change by the second
      // Retry a network hiccup once. If the API itself answered (404 "not found",
      // 501 "not built yet"...), asking again won't change the answer.
      retry: (failures, error) => !(error instanceof ApiError) && failures < 1,
    },
  },
});

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
    </QueryClientProvider>
  </StrictMode>,
);
