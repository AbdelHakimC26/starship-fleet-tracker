"""python -m app.seed  ->  wipe the database and load the development seed."""

from ..db import SessionLocal, reset_db
from .loader import DEV_SEED, load_seed, read_seed


def main() -> None:
    reset_db()
    with SessionLocal() as session:
        counts = load_seed(session, read_seed(DEV_SEED))
    print("Database reset and seeded:", ", ".join(f"{n} {kind}" for kind, n in counts.items()))


if __name__ == "__main__":
    main()
