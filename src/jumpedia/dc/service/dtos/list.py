from dataclasses import dataclass

from jumpedia.shared.domain.entities.list import ListEntity
from jumpedia.shared.domain.typing.list import ListID
from jumpedia.shared.domain.value_objects.list import ListNameStr
from jumpedia.shared.infrastructure.repository.repositories.attribute import AttributeEntity


@dataclass(frozen=True, slots=True)
class ListInfo:
    list: ListEntity
    attributes: tuple[AttributeEntity, ...]
    task_count: int
    is_default_selected_list: bool


@dataclass(frozen=True, slots=True)
class ListSummary:
    name: ListNameStr
    attributes: tuple[AttributeEntity, ...]
    task_count: int
    is_default_selected_list: bool


@dataclass(frozen=True, slots=True)
class PreparedDeleteList:
    list_id: ListID
