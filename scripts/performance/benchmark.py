"""Build an isolated PostgreSQL fixture and compare the exact public profile queries."""

import argparse
import json
import os
import statistics
import sys
import time
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

ROOT = Path(__file__).resolve().parents[2]
PROFILE = """
    SELECT year,season_id,round_id,round_name,round_number AS number,session_id,kind,
           position,status,driver_id,driver_name,constructor_id,constructor_name
    FROM v_driver_history WHERE {column}=:id
    ORDER BY year DESC,round_number DESC,kind,position NULLS LAST,driver_id
"""
QUERIES = {"driver_id": 417, "constructor_id": 17, "circuit_id": 17}


def measure(db):
    stats = {}
    for column, sample_id in QUERIES.items():
        explain = text("EXPLAIN (ANALYZE,BUFFERS,FORMAT JSON) " + PROFILE.format(column=column))
        samples = [db.execute(explain, {"id": sample_id}).scalar_one()[0] for _ in range(6)]
        samples = sorted(samples[1:], key=lambda s: s["Execution Time"])
        median = samples[2]
        stats[column] = {
            "ms": median["Execution Time"],
            "hit": median["Plan"]["Shared Hit Blocks"],
            "read": median["Plan"]["Shared Read Blocks"],
            "rows": median["Plan"]["Actual Rows"],
            "samples_ms": [s["Execution Time"] for s in samples],
            "plan": median["Plan"],
        }
    return stats


def write_sample(db):
    """Measure 1000 new draft results through the normal entry point, rollback each trial."""
    durations = []
    for _ in range(4):
        trial = db.begin_nested()
        season = db.scalar(text("INSERT INTO seasons(year,name) VALUES (9998,'Write sample') RETURNING id"))
        db.execute(
            text("""
            INSERT INTO rounds(season_id,circuit_id,number,name)
            SELECT :season,1,g,'Write sample' FROM generate_series(1,50) g
        """),
            {"season": season},
        )
        db.execute(
            text("""
            INSERT INTO sessions(round_id,kind) SELECT id,'race' FROM rounds WHERE season_id=:season
        """),
            {"season": season},
        )
        entry = db.scalar(
            text("INSERT INTO entries(season_id,constructor_id) VALUES (:s,1) RETURNING id"), {"s": season}
        )
        start = time.perf_counter()
        db.execute(
            text("""
            SELECT put_result(s.id,slot,:entry,jsonb_build_object('position',slot,'status','finished'),'write sample')
            FROM sessions s JOIN rounds r ON r.id=s.round_id CROSS JOIN generate_series(1,20) slot
            WHERE r.season_id=:season
        """),
            {"entry": entry, "season": season},
        ).close()
        durations.append((time.perf_counter() - start) * 1000)
        trial.rollback()
    return round(statistics.median(durations[1:]), 3)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=int, default=100_000, help="Number of results, multiple of 20")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.rows < 1000 or args.rows % 20 or args.rows > 5_000_000:
        parser.error("--rows must be 1000..5000000 and divisible by 20")
    url = make_url(os.environ["BENCH_DATABASE_URL"])
    if not (url.database or "").startswith("f1_bench_"):
        parser.error("Provide an empty, dedicated f1_bench_* database")
    sys.path.insert(0, str(ROOT / "backend"))
    engine = create_engine(url)
    cfg = Config(str(ROOT / "backend/alembic.ini"))
    cfg.set_main_option("script_location", str(ROOT / "backend/migrations"))
    with engine.connect() as db:
        if db.scalar(text("SELECT count(*) FROM pg_tables WHERE schemaname='public'")):
            parser.error("Benchmark database must be empty. Choose a new database name.")
        db.commit()
        cfg.attributes["connection"] = db
        command.upgrade(cfg, "0005_access")
        before = time.perf_counter()
        # Execute the checked-in fixture one statement at a time with bound integers.
        source = Path(__file__).with_name("seed.sql").read_text("utf8")
        for statement in source.split(";"):
            if statement.strip():
                db.execute(text(statement), {"nrounds": args.rows // 20}).close()
        db.commit()
        elapsed = round(time.perf_counter() - before, 3)
        db.execute(text("ANALYZE"))
        db.commit()
        counts = dict(db.execute(text("SELECT count(*) AS results FROM race_results")).mappings().one())
        result = {
            "postgres": db.scalar(text("SHOW server_version")),
            "counts": counts,
            "seed_seconds": elapsed,
            "before": measure(db),
            "write_before_ms": write_sample(db),
        }
        db.commit()
        before = time.perf_counter()
        command.upgrade(cfg, "0006_performance")
        result["index_creation_seconds"] = round(time.perf_counter() - before, 3)
        result["index_bytes"] = dict(
            db.execute(
                text("""
            SELECT indexrelname,pg_relation_size(indexrelid) FROM pg_stat_user_indexes
            WHERE indexrelname IN ('participations_driver_session','participations_entry_session',
                                   'rounds_circuit_season')
        """)
            ).all()
        )
        result["after"] = measure(db)
        result["write_after_ms"] = write_sample(db)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", "utf8")
    for key in QUERIES:
        print(key, *(result[stage][key]["ms"] for stage in ("before", "after")), "ms")


if __name__ == "__main__":
    main()
