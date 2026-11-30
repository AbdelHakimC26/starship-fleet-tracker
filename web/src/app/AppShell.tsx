import { NavLink, Outlet } from "react-router";
import { APP_NAME } from "../config";
import styles from "./AppShell.module.css";

const NAV = [
  { to: "/", label: "Fleet", end: true },
  { to: "/flights", label: "Flights", end: false },
  { to: "/starbase", label: "Starbase", end: false },
  { to: "/admin", label: "Admin", end: false },
];

/** The frame around every page: top bar on desktop, tab bar at the bottom on phones. */
export function AppShell() {
  return (
    <div className={styles.shell}>
      <header className={styles.header}>
        <NavLink to="/" className={styles.brand}>
          <span className={styles.mark} aria-hidden>
            <i />
            <i />
            <i />
            <i />
            <i />
          </span>
          {APP_NAME}
        </NavLink>
        <nav className={styles.nav} aria-label="Main">
          {NAV.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              className={({ isActive }) => (isActive ? `${styles.link} ${styles.active}` : styles.link)}
            >
              {item.label}
            </NavLink>
          ))}
        </nav>
      </header>
      <main className={styles.main}>
        <Outlet />
      </main>
      <footer className={styles.footer}>
        Unofficial fan project. Not affiliated with SpaceX. Every fact links to its source.
      </footer>
    </div>
  );
}
