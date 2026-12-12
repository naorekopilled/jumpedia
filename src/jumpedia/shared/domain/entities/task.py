from dataclasses import dataclass

from jumpedia.shared.domain.entities.base import BaseEntity
from jumpedia.shared.domain.typing.task import TaskID
lazy from jumpedia.shared.domain.typing.list import ListID
lazy from jumpedia.shared.domain.value_objects.datetime import DateTimeWrapper
lazy from jumpedia.shared.domain.value_objects.field_slot import FieldSlotStr


@dataclass(frozen=True, slots=True)
class TaskEntity(BaseEntity[TaskID]):
    list_id: ListID
    name: FieldSlotStr
    created_at: DateTimeWrapper

    @property
    def task_id(self) -> TaskID:
        return self.key[0]
