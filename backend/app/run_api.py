"""Start the API with an encoded DSN for the separate importer account."""

import os

import uvicorn
from sqlalchemy.engine import URL

if __name__ == "__main__":
    if password := os.getenv("IMPORT_PASSWORD"):
        url = URL.create(
            "postgresql+psycopg",
            username="f1_loader",
            password=password,
            host=os.environ["PGHOST"],
            database=os.environ["PGDATABASE"],
        )
        os.environ["IMPORT_DATABASE_URL"] = url.render_as_string(hide_password=False)
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000)
