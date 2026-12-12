from dataclasses import dataclass

from jumpedia.shared.domain.entities.base import BaseEntity
from jumpedia.shared.domain.typing.collection_entry import CollectionEntryID
lazy from jumpedia.shared.domain.typing.attribute import AttributeID
lazy from jumpedia.shared.domain.value_objects.field_slot import FieldSlotStr


@dataclass(frozen=True, slots=True)
class CollectionEntryEntity(BaseEntity[CollectionEntryID]):
    attribute_id: AttributeID
    value: FieldSlotStr

    @property
    def collection_entry_id(self) -> CollectionEntryID:
        return self.key[0]
