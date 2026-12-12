from dataclasses import dataclass

from jumpedia.shared.domain.entities.base import BaseEntity
from jumpedia.shared.domain.typing.list import ListID
lazy from jumpedia.shared.domain.typing.community import CommunityID
lazy from jumpedia.shared.domain.value_objects.list import ListNameStr


@dataclass(frozen=True, slots=True)
class ListEntity(BaseEntity[ListID]):
    community_id: CommunityID
    name: ListNameStr

    @property
    def list_id(self) -> ListID:
        return self.key[0]
