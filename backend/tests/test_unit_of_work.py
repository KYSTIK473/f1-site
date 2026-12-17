import pytest
from sqlalchemy import event, insert, select

from app.tables import drivers
from app.unit_of_work import UnitOfWorkDecorator


@pytest.mark.parametrize("failure", ["handler", "commit"])
def test_failed_command_rolls_back_before_retry(db, failure):
    def fail(*args):
        raise RuntimeError(failure)

    def create_driver(name: str, fail_after_insert: bool = False):
        driver_id = db.scalar(insert(drivers).values(name=name).returning(drivers.c.id))
        if fail_after_insert:
            fail()
        return driver_id

    if failure == "commit":
        event.listen(db, "before_commit", fail, once=True)

    command = UnitOfWorkDecorator(create_driver, db)
    with pytest.raises(RuntimeError, match=failure):
        command("Failed driver", fail_after_insert=failure == "handler")

    assert not db.in_transaction()
    assert db.scalar(select(drivers.c.id).where(drivers.c.name == "Failed driver")) is None

    driver_id = command(name="Retried driver")
    assert not db.in_transaction()
    assert db.scalar(select(drivers.c.name).where(drivers.c.id == driver_id)) == "Retried driver"
