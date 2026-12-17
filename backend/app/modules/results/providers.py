from .correct_result.provider import CorrectResultProvider
from .disqualify_result.provider import DisqualifyResultProvider
from .get_protocol.provider import GetProtocolProvider
from .list_audit.provider import ListAuditProvider
from .publish_session.provider import PublishSessionProvider
from .put_result.provider import PutResultProvider
from .remove_result.provider import RemoveResultProvider

providers = (
    GetProtocolProvider(),
    PutResultProvider(),
    RemoveResultProvider(),
    CorrectResultProvider(),
    PublishSessionProvider(),
    DisqualifyResultProvider(),
    ListAuditProvider(),
)
