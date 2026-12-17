"""Common PostgreSQL expressions for championship places and countback."""

from sqlalchemy import case, func
from sqlalchemy.dialects.postgresql import aggregate_order_by, array, array_agg


def race_finishes(kind, position):
    # The sentinel puts an extra finish ahead of an otherwise identical shorter list.
    finishes = array_agg(aggregate_order_by(position, position)).filter(
        kind == "race", position.is_not(None)
    )
    return finishes + array([2147483647])


def championship_rank(points, finishes, *partition):
    order = (points.desc().nulls_last(), finishes.asc().nulls_last())
    rank = func.rank().over(partition_by=partition, order_by=order)
    return case((points.is_not(None), rank))
