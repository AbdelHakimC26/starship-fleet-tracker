import { Link } from "react-router";
import { EmptyState } from "../components/States";

export function NotFoundPage() {
  return (
    <EmptyState title="Nothing here">
      That page doesn't exist. <Link to="/">Back to the fleet</Link>
    </EmptyState>
  );
}
