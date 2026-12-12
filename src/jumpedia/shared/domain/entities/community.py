from dataclasses import dataclass

from jumpedia.shared.domain.entities.base import BaseEntity
from jumpedia.shared.domain.typing.community import CommunityID
lazy from jumpedia.shared.domain.typing.list import ListID
lazy from jumpedia.shared.domain.value_objects.community import (
    CommunityLimits,
    CommunityNameStr,
)
lazy from jumpedia.shared.domain.value_objects.datetime import DateTimeWrapper


@dataclass(frozen=True, slots=True)
class CommunityEntity(BaseEntity[CommunityID]):
    name: CommunityNameStr
    default_selected_list_id: ListID | None
    created_at: DateTimeWrapper
    limits: CommunityLimits

    @property
    def community_id(self) -> CommunityID:
        return self.key[0]
