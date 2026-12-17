"""Print the PostgreSQL SELECT used by a report or the standings endpoint."""

import argparse

from sqlalchemy.dialects import postgresql

from app.modules.analytics.get_report.queries import QUERIES
from app.modules.standings.get_standings.query import standings_query


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", choices=[*sorted(QUERIES), "standings"])
    parser.add_argument("--season-id", type=int)
    parser.add_argument("--group", choices=("drivers", "constructors"))
    args = parser.parse_args()
    if args.report == "standings":
        if args.season_id is None:
            parser.error("standings requires --season-id")
        statement = standings_query(args.season_id, args.group or "drivers")
    else:
        if args.group is not None:
            parser.error("--group applies only to standings")
        statement = QUERIES[args.report](args.season_id)

    compiled = statement.compile(
        dialect=postgresql.dialect(),
        compile_kwargs={"literal_binds": True},
    )
    print(f"{compiled};")


if __name__ == "__main__":
    main()
