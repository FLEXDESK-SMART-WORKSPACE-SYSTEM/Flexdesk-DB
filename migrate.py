from pathlib import Path
import os

import psycopg
from psycopg import sql
from dotenv import load_dotenv
from sqlalchemy.engine import make_url

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT.parent / "Flexdesk-backend"
load_dotenv(BACKEND / ".env")
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg://postgres:5432@127.0.0.1:5432/flexdesk")
def postgres_database_url():
    parsed_url = make_url(DATABASE_URL)
    if parsed_url.get_backend_name() != "postgresql" or not parsed_url.database:
        raise ValueError("DATABASE_URL must specify a PostgreSQL database name.")
    return parsed_url


def ensure_database() -> None:
    parsed_url = postgres_database_url()
    admin_url = parsed_url.set(
        drivername="postgresql", database="postgres"
    ).render_as_string(hide_password=False)
    with psycopg.connect(admin_url, autocommit=True) as connection:
        exists = connection.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s",
            (parsed_url.database,),
        ).fetchone()
        if not exists:
            connection.execute(
                sql.SQL("CREATE DATABASE {}").format(sql.Identifier(parsed_url.database))
            )


def migrate() -> None:
    ensure_database()
    psycopg_url = postgres_database_url().set(
        drivername="postgresql"
    ).render_as_string(hide_password=False)
    with psycopg.connect(psycopg_url) as connection:
        connection.execute("CREATE TABLE IF NOT EXISTS schema_migrations (version VARCHAR(100) PRIMARY KEY, applied_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP)")
        for path in sorted((ROOT / "migrations").glob("*.sql")):
            version = path.name
            if connection.execute("SELECT 1 FROM schema_migrations WHERE version = %s", (version,)).fetchone():
                continue
            connection.execute(path.read_text(encoding="utf-8"))
            connection.execute("INSERT INTO schema_migrations(version) VALUES (%s) ON CONFLICT DO NOTHING", (version,))
        connection.commit()
    print("Flexdb migrations completed")


if __name__ == "__main__":
    migrate()
