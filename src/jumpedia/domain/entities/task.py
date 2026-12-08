from dataclasses import dataclass

from jumpedia.domain.entities.base import BaseEntity
from jumpedia.domain.typing.task import TaskID
lazy from jumpedia.domain.typing.list import ListID
lazy from jumpedia.domain.value_objects.datetime import DateTimeWrapper
lazy from jumpedia.domain.value_objects.field_slot import FieldSlotStr


@dataclass(frozen=True, slots=True)
class TaskEntity(BaseEntity[TaskID]):
    list_id: ListID
    name: FieldSlotStr
    created_at: DateTimeWrapper

    @property
    def task_id(self) -> TaskID:
        return self.key[0]
