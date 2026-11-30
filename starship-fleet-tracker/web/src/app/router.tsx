import { createBrowserRouter } from "react-router";
import { AdminPage } from "../features/admin/AdminPage";
import { FleetPage } from "../features/fleet/FleetPage";
import { FlightsPage } from "../features/flights/FlightsPage";
import { ReadinessPage } from "../features/flights/ReadinessPage";
import { StarbasePage } from "../features/starbase/StarbasePage";
import { VehiclePage } from "../features/vehicle/VehiclePage";
import { AppShell } from "./AppShell";
import { NotFoundPage } from "./NotFoundPage";

/** Every page of the app. Each feature folder owns its page(s). */
export const router = createBrowserRouter([
  {
    path: "/",
    element: <AppShell />,
    children: [
      { index: true, element: <FleetPage /> },
      { path: "vehicles/:serial", element: <VehiclePage /> },
      { path: "flights", element: <FlightsPage /> },
      { path: "flights/:number", element: <ReadinessPage /> },
      { path: "starbase", element: <StarbasePage /> },
      { path: "admin", element: <AdminPage /> },
      { path: "*", element: <NotFoundPage /> },
    ],
  },
]);
