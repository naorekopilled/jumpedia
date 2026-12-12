from dataclasses import dataclass

from jumpedia.shared.domain.entities.base import BaseEntity
from jumpedia.shared.domain.typing.attribute import AttributeID
from jumpedia.shared.domain.typing.list import ListID
from jumpedia.shared.domain.typing.task import TaskID
from jumpedia.shared.domain.value_objects.index import Index
lazy from jumpedia.shared.domain.value_objects.field_slot import FieldSlotStr


@dataclass(frozen=True, slots=True)
class FieldSlotEntity(BaseEntity[TaskID, AttributeID, Index]):
    list_id: ListID
    slot: FieldSlotStr

    @property
    def task_id(self) -> TaskID:
        return self.key[0]

    @property
    def attribute_id(self) -> AttributeID:
        return self.key[1]

    @property
    def index(self) -> Index:
        return self.key[2]
