from dataclasses import dataclass

from jumpedia.shared.domain.entities.base import BaseEntity
from jumpedia.shared.domain.typing.attribute import AttributeID
from jumpedia.shared.domain.typing.member_task import MemberTaskID
from jumpedia.shared.domain.value_objects.index import Index
lazy from jumpedia.shared.domain.value_objects.field_slot import FieldSlotStr


@dataclass(frozen=True, slots=True)
class MemberFieldSlotEntity(BaseEntity[MemberTaskID, AttributeID, Index]):
    slot: FieldSlotStr

    @property
    def member_task_id(self) -> MemberTaskID:
        return self.key[0]

    @property
    def attribute_id(self) -> AttributeID:
        return self.key[1]

    @property
    def index(self) -> Index:
        return self.key[2]
