"""Portable import format. References are scoped to the package's provider."""

import gzip
import json
import os
from datetime import date
from pathlib import Path
from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)

Key = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=160)]
Positive = Annotated[int, Field(gt=0)]
Kind = Literal["race", "sprint", "qualifying"]


class Row(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    key: Key


class Driver(Row):
    name: Key
    nationality: Key | None = None


class Constructor(Row):
    name: Key
    predecessor: Key | None = None


class Circuit(Row):
    name: Key
    country: Key | None = None


class Season(Row):
    year: Annotated[int, Field(ge=1950, le=9999)]
    name: Key


class Round(Row):
    season: Key
    circuit: Key
    number: Positive
    name: str = Field(min_length=1, max_length=500)
    race_date: date | None = None

    @field_validator("race_date", mode="before")
    @classmethod
    def parse_race_date(cls, value):
        return date.fromisoformat(value) if isinstance(value, str) else value


class RaceResult(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    driver: Key
    constructor: Key
    position: Positive | None = None
    grid: Annotated[int, Field(ge=0)] | None = None
    status: Literal["finished", "classified", "unclassified", "dnf", "dns", "dsq"] | None = None
    fastest_lap: bool | None = None


class QualifyingResult(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    driver: Key
    constructor: Key
    position: Positive | None = None
    q1_ms: Positive | None = None
    q2_ms: Positive | None = None
    q3_ms: Positive | None = None


class Session(Row):
    round: Key
    kind: Kind
    publish: bool = False
    full_points: bool | None = None
    results: list[RaceResult | QualifyingResult]

    @model_validator(mode="after")
    def validate_protocol(self):
        expected = QualifyingResult if self.kind == "qualifying" else RaceResult
        drivers = set()
        positions = set()
        for index, row in enumerate(self.results):
            # Position-only rows are valid in either protocol, with the same meaning.
            if not isinstance(row, expected):
                self.results[index] = expected.model_validate(row.model_dump(exclude_unset=True))
            if row.driver in drivers or (row.position is not None and row.position in positions):
                raise ValueError(f"Duplicate driver or position in {self.key}")
            drivers.add(row.driver)
            positions.add(row.position)
        return self


class Omission(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    round: Key
    kind: Kind
    reason: Key


class Package(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    version: Literal[1]
    source: Key
    drivers: list[Driver]
    constructors: list[Constructor]
    circuits: list[Circuit]
    seasons: list[Season]
    rounds: list[Round]
    sessions: list[Session]
    omissions: list[Omission] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_references(self):
        keys = {}
        for name in ("drivers", "constructors", "circuits", "seasons", "rounds", "sessions"):
            values = getattr(self, name)
            keys[name] = {row.key for row in values}
            if len(keys[name]) != len(values):
                raise ValueError(f"Duplicate external key in {name}")
        for team in self.constructors:
            if team.predecessor is not None and team.predecessor not in keys["constructors"]:
                raise ValueError(f"Unknown predecessor of {team.key}")
        for event in self.rounds:
            if event.season not in keys["seasons"] or event.circuit not in keys["circuits"]:
                raise ValueError(f"Unknown reference in round {event.key}")
        for session in self.sessions:
            if session.round not in keys["rounds"]:
                raise ValueError(f"Unknown round in {session.key}")
            for result in session.results:
                if result.driver not in keys["drivers"] or result.constructor not in keys["constructors"]:
                    raise ValueError(f"Unknown driver or constructor in {session.key}")
        provided = {(session.round, session.kind) for session in self.sessions}
        for missing in self.omissions:
            key = (missing.round, missing.kind)
            if missing.round not in keys["rounds"] or key in provided:
                raise ValueError(f"Invalid coverage note in {key}")
            provided.add(key)
        return self


def read_package(path: Path) -> Package:
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as handle:
        return Package.model_validate(json.load(handle))


def data_directory():
    return Path(os.getenv("F1_DATA_DIR") or Path(__file__).resolve().parents[4] / "data")
