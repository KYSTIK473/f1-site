from fastapi import APIRouter

from .circuits.create.controller import router as create_circuits
from .circuits.delete.controller import router as delete_circuits
from .circuits.get.controller import router as get_circuits
from .circuits.list.controller import router as list_circuits
from .circuits.patch.controller import router as patch_circuits
from .constructors.create.controller import router as create_constructors
from .constructors.delete.controller import router as delete_constructors
from .constructors.get.controller import router as get_constructors
from .constructors.list.controller import router as list_constructors
from .constructors.patch.controller import router as patch_constructors
from .drivers.create.controller import router as create_drivers
from .drivers.delete.controller import router as delete_drivers
from .drivers.get.controller import router as get_drivers
from .drivers.list.controller import router as list_drivers
from .drivers.patch.controller import router as patch_drivers
from .entries.create.controller import router as create_entries
from .entries.delete.controller import router as delete_entries
from .entries.get.controller import router as get_entries
from .entries.list.controller import router as list_entries
from .entries.patch.controller import router as patch_entries
from .rounds.create.controller import router as create_rounds
from .rounds.delete.controller import router as delete_rounds
from .rounds.get.controller import router as get_rounds
from .rounds.list.controller import router as list_rounds
from .rounds.patch.controller import router as patch_rounds
from .rules.get.controller import router as get_rules
from .rules.list.controller import router as list_rules
from .seasons.create.controller import router as create_seasons
from .seasons.delete.controller import router as delete_seasons
from .seasons.get.controller import router as get_seasons
from .seasons.list.controller import router as list_seasons
from .seasons.patch.controller import router as patch_seasons
from .sessions.create.controller import router as create_sessions
from .sessions.delete.controller import router as delete_sessions
from .sessions.get.controller import router as get_sessions
from .sessions.list.controller import router as list_sessions
from .sessions.patch.controller import router as patch_sessions

router = APIRouter(tags=["catalog"])

for operation_router in (
    list_seasons,
    get_seasons,
    create_seasons,
    patch_seasons,
    delete_seasons,
    list_circuits,
    get_circuits,
    create_circuits,
    patch_circuits,
    delete_circuits,
    list_drivers,
    get_drivers,
    create_drivers,
    patch_drivers,
    delete_drivers,
    list_constructors,
    get_constructors,
    create_constructors,
    patch_constructors,
    delete_constructors,
    list_rounds,
    get_rounds,
    create_rounds,
    patch_rounds,
    delete_rounds,
    list_sessions,
    get_sessions,
    create_sessions,
    patch_sessions,
    delete_sessions,
    list_entries,
    get_entries,
    create_entries,
    patch_entries,
    delete_entries,
    list_rules,
    get_rules,
):
    router.include_router(operation_router)
