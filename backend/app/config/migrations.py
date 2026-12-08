import os

from sqlalchemy import text

from app.config.db import engine

MIGRATIONS_TABLE = """
CREATE TABLE IF NOT EXISTS schema_migrations (
    version VARCHAR(255) PRIMARY KEY,
    applied_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
)
"""


def apply_migrations():
    migrations_dir = os.path.join(os.path.dirname(__file__), "..", "migrations")
    migration_files = sorted(f for f in os.listdir(migrations_dir) if f.endswith(".sql"))

    with engine.begin() as connection:
        acquired = connection.execute(
            text("SELECT GET_LOCK('bienal_migrations', 300)")
        ).scalar()
        if acquired != 1:
            raise RuntimeError("No se pudo adquirir el lock de migraciones")

        try:
            connection.execute(text(MIGRATIONS_TABLE))
            applied = {
                row[0]
                for row in connection.execute(text("SELECT version FROM schema_migrations"))
            }

            for migration_file in migration_files:
                if migration_file in applied:
                    continue

                file_path = os.path.join(migrations_dir, migration_file)
                with open(file_path, "r", encoding="utf-8") as file:
                    sql_script = file.read()

                print(f"Ejecutando {migration_file}...")
                connection.execute(text(sql_script))
                connection.execute(
                    text("INSERT INTO schema_migrations (version) VALUES (:version)"),
                    {"version": migration_file},
                )
        finally:
            connection.execute(text("SELECT RELEASE_LOCK('bienal_migrations')"))

    print("Migraciones aplicadas con éxito.")
