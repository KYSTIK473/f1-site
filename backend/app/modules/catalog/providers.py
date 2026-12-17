from .circuits.create.provider import CreateCircuitProvider
from .circuits.delete.provider import DeleteCircuitProvider
from .circuits.get.provider import GetCircuitProvider
from .circuits.list.provider import ListCircuitsProvider
from .circuits.patch.provider import PatchCircuitProvider
from .constructors.create.provider import CreateConstructorProvider
from .constructors.delete.provider import DeleteConstructorProvider
from .constructors.get.provider import GetConstructorProvider
from .constructors.list.provider import ListConstructorsProvider
from .constructors.patch.provider import PatchConstructorProvider
from .drivers.create.provider import CreateDriverProvider
from .drivers.delete.provider import DeleteDriverProvider
from .drivers.get.provider import GetDriverProvider
from .drivers.list.provider import ListDriversProvider
from .drivers.patch.provider import PatchDriverProvider
from .entries.create.provider import CreateEntryProvider
from .entries.delete.provider import DeleteEntryProvider
from .entries.get.provider import GetEntryProvider
from .entries.list.provider import ListEntriesProvider
from .entries.patch.provider import PatchEntryProvider
from .rounds.create.provider import CreateRoundProvider
from .rounds.delete.provider import DeleteRoundProvider
from .rounds.get.provider import GetRoundProvider
from .rounds.list.provider import ListRoundsProvider
from .rounds.patch.provider import PatchRoundProvider
from .rules.get.provider import GetRuleProvider
from .rules.list.provider import ListRulesProvider
from .seasons.create.provider import CreateSeasonProvider
from .seasons.delete.provider import DeleteSeasonProvider
from .seasons.get.provider import GetSeasonProvider
from .seasons.list.provider import ListSeasonsProvider
from .seasons.patch.provider import PatchSeasonProvider
from .sessions.create.provider import CreateSessionProvider
from .sessions.delete.provider import DeleteSessionProvider
from .sessions.get.provider import GetSessionProvider
from .sessions.list.provider import ListSessionsProvider
from .sessions.patch.provider import PatchSessionProvider

providers = (
    CreateCircuitProvider(),
    DeleteCircuitProvider(),
    GetCircuitProvider(),
    ListCircuitsProvider(),
    PatchCircuitProvider(),
    CreateConstructorProvider(),
    DeleteConstructorProvider(),
    GetConstructorProvider(),
    ListConstructorsProvider(),
    PatchConstructorProvider(),
    CreateDriverProvider(),
    DeleteDriverProvider(),
    GetDriverProvider(),
    ListDriversProvider(),
    PatchDriverProvider(),
    CreateEntryProvider(),
    DeleteEntryProvider(),
    GetEntryProvider(),
    ListEntriesProvider(),
    PatchEntryProvider(),
    CreateRoundProvider(),
    DeleteRoundProvider(),
    GetRoundProvider(),
    ListRoundsProvider(),
    PatchRoundProvider(),
    GetRuleProvider(),
    ListRulesProvider(),
    CreateSeasonProvider(),
    DeleteSeasonProvider(),
    GetSeasonProvider(),
    ListSeasonsProvider(),
    PatchSeasonProvider(),
    CreateSessionProvider(),
    DeleteSessionProvider(),
    GetSessionProvider(),
    ListSessionsProvider(),
    PatchSessionProvider(),
)
