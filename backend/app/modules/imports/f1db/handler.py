"""Convert the pinned F1DB CSV release to the offline package format."""

import csv
import hashlib
import io
import zipfile
from collections import Counter, defaultdict

from ..package import Package

BASE_RELEASE = "v2024.24.0"
RELEASES = {
    BASE_RELEASE: "fbeb197d4c16eb874f1dc27795bb1af1b7521c10038a2dbc5007cf9030cbbd3e",
    "v2026.21.0": "8c33f41f7e095e995634305a33b28bd8638366056f877109ffc290d06d341950",
}
# F1DB renamed these circuits between the two releases. Their coordinates and race histories match.
CIRCUIT_KEYS = {"lusail": "losail", "sirius": "sochi"}
# Fractional or double race points cannot be inferred from the standard scale.
SPECIAL = {(1975, 4), (1975, 12), (1984, 7), (1991, 16), (2009, 2), (2014, 19), (2021, 12)}


def integer(value):
    return int(value) if value else None


def convert(data: bytes, years: set[int], release: str = BASE_RELEASE):
    if hashlib.sha256(data).hexdigest() != RELEASES[release]:
        raise ValueError(f"Unexpected F1DB checksum for {release}")
    archive = zipfile.ZipFile(io.BytesIO(data))

    def rows(table):
        with archive.open(f"f1db-{table}.csv") as handle:
            yield from csv.DictReader(io.TextIOWrapper(handle, encoding="utf-8"))

    countries = {row["id"]: row for row in rows("countries")}
    races = {r["id"]: r for r in rows("races") if int(r["year"]) in years}
    pkg = {"version": 1, "source": "f1db", "sessions": [], "rounds": [], "seasons": [], "omissions": []}
    omissions = Counter()
    drivers, constructors, circuits = set(), set(), set()
    for year in sorted({int(r["year"]) for r in races.values()}):
        pkg["seasons"].append({"key": str(year), "year": year, "name": f"Formula One {year}"})
    for rid, race in races.items():
        circuits.add(race["circuitId"])
        pkg["rounds"].append(
            {
                "key": rid,
                "season": race["year"],
                "circuit": CIRCUIT_KEYS.get(race["circuitId"], race["circuitId"]),
                "name": race["officialName"],
                "number": int(race["round"]),
                "race_date": race["date"] or None,
            }
        )
    for kind, source_table in (("race", "race"), ("qualifying", "qualifying"), ("sprint", "sprint-race")):
        groups = defaultdict(list)
        for row in rows(f"races-{source_table}-results"):
            if row["raceId"] in races:
                groups[row["raceId"]].append(row)
        for rid, group in groups.items():
            race = races[rid]
            if len({r["driverId"] for r in group}) != len(group) or any(
                r.get("sharedCar") == "true" for r in group
            ):
                omissions[f"{kind}: multiple cars or shared drive"] += 1
                pkg["omissions"].append(
                    {
                        "round": rid,
                        "kind": kind,
                        "reason": "Протокол включает совместное вождение или несколько автомобилей у пилота.",
                    }
                )
                continue
            positions = [r["positionNumber"] for r in group if r["positionNumber"]]
            if len(set(positions)) != len(positions):
                omissions[f"{kind}: tied classification"] += 1
                pkg["omissions"].append(
                    {
                        "round": rid,
                        "kind": kind,
                        "reason": "В источнике несколько участников делят одну позицию.",
                    }
                )
                continue
            if kind != "qualifying" and sum(r["fastestLap"] == "true" for r in group) > 1:
                omissions[f"{kind}: shared fastest lap"] += 1
                pkg["omissions"].append(
                    {
                        "round": rid,
                        "kind": kind,
                        "reason": "В источнике несколько пилотов разделили быстрый круг.",
                    }
                )
                continue
            session = {
                "key": f"{rid}/{kind}",
                "round": rid,
                "kind": kind,
                "publish": True,
                "full_points": (int(race["year"]), int(race["round"])) not in SPECIAL or kind != "race",
                "results": [],
            }
            for r in group:
                status = r["positionText"]
                result = {
                    "driver": r["driverId"],
                    "constructor": r["constructorId"],
                    "position": integer(r["positionNumber"]),
                }
                if kind == "qualifying":
                    for n in range(1, 4):
                        result[f"q{n}_ms"] = integer(r[f"q{n}Millis"])
                else:
                    if status in {"DNQ", "DNPQ", "DNP", "EX"}:
                        # Non-qualifiers and pre-race exclusions have no race classification.
                        omissions[f"{kind}: {status} entries"] += 1
                        continue
                    if r["positionNumber"]:
                        result["status"] = "classified" if r["reasonRetired"] else "finished"
                    elif status == "NC":
                        # Count a non-classified start only when the source records completed laps.
                        result["status"] = "unclassified" if int(r["laps"] or 0) > 0 else None
                    else:
                        result["status"] = {"DNF": "dnf", "DNS": "dns", "DSQ": "dsq"}[status]
                    result.update(
                        grid=0 if r["gridPositionText"] == "PL" else integer(r["gridPositionNumber"]),
                        fastest_lap={"true": True, "false": False, "": None}[r["fastestLap"]],
                    )
                drivers.add(r["driverId"])
                constructors.add(r["constructorId"])
                session["results"].append({k: v for k, v in result.items() if v is not None})
            if session["results"]:
                pkg["sessions"].append(session)
    pkg["drivers"] = [
        {
            "key": d["id"],
            "name": d["name"],
            "nationality": countries[d["nationalityCountryId"]]["demonym"] or None,
        }
        for d in rows("drivers")
        if d["id"] in drivers
    ]
    pkg["constructors"] = [
        {"key": c["id"], "name": c["name"]} for c in rows("constructors") if c["id"] in constructors
    ]
    # The works team's own account documents its takeover of Brawn GP (docs/import.md).
    if {"mercedes", "brawn"} <= constructors:
        next(c for c in pkg["constructors"] if c["key"] == "mercedes")["predecessor"] = "brawn"
    pkg["circuits"] = [
        {
            "key": CIRCUIT_KEYS.get(c["id"], c["id"]),
            "name": c["fullName"],
            "country": countries[c["countryId"]]["name"],
        }
        for c in rows("circuits")
        if c["id"] in circuits
    ]
    Package.model_validate(pkg)
    return pkg, omissions
