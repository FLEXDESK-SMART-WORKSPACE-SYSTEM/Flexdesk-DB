import argparse
from pathlib import Path

import psycopg
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT.parent / "Flexdesk-backend"
load_dotenv(BACKEND / ".env")

from migrate import postgres_database_url


def seed_catalog(dry_run: bool = False) -> None:
    if dry_run:
        print("Dry run: the location catalog was not changed.")
        return

    sql = (ROOT / "seed" / "locations.sql").read_text(encoding="utf-8")
    database_url = postgres_database_url().set(
        drivername="postgresql"
    ).render_as_string(hide_password=False)
    with psycopg.connect(database_url) as connection:
        connection.execute(sql)
        connection.commit()
    print("FLEXDESK location catalog seed completed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Idempotently seed the FLEXDESK location catalog.")
    parser.add_argument("--dry-run", action="store_true")
    seed_catalog(parser.parse_args().dry_run)
