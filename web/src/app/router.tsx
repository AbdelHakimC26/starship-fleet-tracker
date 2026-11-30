import { createBrowserRouter } from "react-router";

/**
 * A placeholder until the v3 shell exists: every address shows one line of text.
 *
 * TODO(you): the v3 shell from the design canvas: the glass tab bar with Fleet, Flights,
 * Calls, Map and You, and a route for each tab.
 */
export const router = createBrowserRouter([
  { path: "*", element: <p>The v3 app is being built.</p> },
]);
