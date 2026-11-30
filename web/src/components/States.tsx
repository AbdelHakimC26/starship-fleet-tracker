import type { ReactNode } from "react";
import { ApiError } from "../api/client";
import styles from "./States.module.css";

export function Loading({ label = "Loading" }: { label?: string }) {
  return (
    <div className={styles.loading} role="status">
      <span className={styles.bar} />
      <span className={styles.bar} />
      <span className={styles.bar} />
      <span className="visually-hidden">{label}</span>
    </div>
  );
}

export function EmptyState({ title, children }: { title: string; children?: ReactNode }) {
  return (
    <div className={styles.box}>
      <h3>{title}</h3>
      {children && <div className={styles.text}>{children}</div>}
    </div>
  );
}

export function ErrorState({ error }: { error: unknown }) {
  if (error instanceof ApiError && error.status === 501) {
    return <EmptyState title="Not built yet">{error.message}</EmptyState>;
  }
  if (error instanceof ApiError && error.status === 404) {
    return <EmptyState title="Not found">{error.message}</EmptyState>;
  }
  return (
    <EmptyState title="Can't reach the API">
      Is the backend running? Start it with <code>uvicorn app.main:app --reload</code> in the
      backend folder.
    </EmptyState>
  );
}
