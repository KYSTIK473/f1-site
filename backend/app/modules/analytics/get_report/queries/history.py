from sqlalchemy import true


def in_season(history, season_id: int | None):
    if season_id is None:
        return true()
    return history.c.season_id == season_id
