from dataclasses import dataclass

from jumpedia.shared.infrastructure.repository.db.models import ListID
from jumpedia.shared.domain.typing.member import MemberID
from jumpedia.shared.domain.typing.task import TaskID


@dataclass(frozen=True, slots=True)
class MemberTaskInsert:
    member_id: MemberID
    list_id: ListID
    task_id: TaskID
    given_by: MemberID
