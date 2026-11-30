import page from "../page.module.css";

/**
 * TODO(you): the event entry form. It's how every fact gets into the app in phase 1.
 *
 * It POSTs to /api/events with the X-Admin-Token header. The body (see EventCreate in
 * backend/app/schemas/event.py, or try it out at http://127.0.0.1:8000/docs):
 *   type, occurred_at (with time zone), precision, vehicles (serials), location (code),
 *   flight (number), outcome, summary, details (JSON), sources (at least one)
 *
 * Nice touches once it works: remember the last vehicle and location, paste a stream
 * link with ?t=5040 and fill media_offset_s from it, and invalidate the "vehicles" and
 * "timeline" queries after saving so the fleet board updates at once.
 */
export function AdminPage() {
  return (
    <>
      <header className={page.header}>
        <div>
          <p className="eyebrow">Admin</p>
          <h1 className={page.title}>Record an event</h1>
          <p className={page.lede}>
            Every fact enters through here, and every fact needs a source. A vehicle's status is
            never typed in: it follows from its events.
          </p>
        </div>
      </header>
      <div className={page.todo}>
        <strong>Yours to build.</strong> The form posts to <code>POST /api/events</code>; the
        contract and an example are in <code>src/features/admin/AdminPage.tsx</code> and at{" "}
        <code>/docs</code> on the API.
      </div>
    </>
  );
}
