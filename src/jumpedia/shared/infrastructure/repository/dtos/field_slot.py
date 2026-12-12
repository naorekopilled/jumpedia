from dataclasses import dataclass

from jumpedia.shared.domain.typing.attribute import AttributeID
from jumpedia.shared.domain.typing.list import ListID
from jumpedia.shared.domain.typing.task import TaskID
from jumpedia.shared.domain.value_objects.field_slot import FieldSlotStr
from jumpedia.shared.domain.value_objects.index import Index


@dataclass(frozen=True, slots=True)
class FieldSlotInsert:
    list_id: ListID
    task_id: TaskID
    attribute_id: AttributeID
    index: Index
    slot: FieldSlotStr
