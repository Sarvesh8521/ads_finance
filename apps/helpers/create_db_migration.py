import subprocess
import sys
import logging
from sqlalchemy import inspect
from server.db import engine
logger = logging.getLogger("uvicorn")


def run_migrations():
    print("Running migrations (alembic upgrade head)...")
    try:
        subprocess.check_call(["alembic", "upgrade", "head"])
        print("Migrations completed successfully.")
        print("Running initialize_db.py...")
        subprocess.check_call([sys.executable, "initialize_db.py"])
        print("initialize_db.py completed successfully.")
    except subprocess.CalledProcessError as e:
        print(f"Migrations failed: {e}")
        sys.exit(1)


def check_migration_for_create_db():
    inspector = inspect(engine)
    tables = inspector.get_table_names()

    if "permissions" not in tables:
        run_migrations()
    else:
        subprocess.check_call(["alembic", "upgrade", "head"])
        logger.info("Permissions table Exists")
