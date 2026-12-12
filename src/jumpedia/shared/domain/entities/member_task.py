from dataclasses import dataclass

from jumpedia.shared.domain.entities.base import BaseEntity
from jumpedia.shared.domain.typing.list import ListID
from jumpedia.shared.domain.typing.member_task import MemberTaskID
lazy from jumpedia.shared.domain.typing.member import MemberID
lazy from jumpedia.shared.domain.typing.task import TaskID
lazy from jumpedia.shared.domain.value_objects.datetime import DateTimeWrapper


@dataclass(frozen=True, slots=True)
class MemberTaskEntity(BaseEntity[MemberTaskID]):
    member_id: MemberID
    list_id: ListID
    task_id: TaskID
    given_at: DateTimeWrapper
    given_by: MemberID | None

    @property
    def member_task_id(self) -> MemberTaskID:
        return self.key[0]
