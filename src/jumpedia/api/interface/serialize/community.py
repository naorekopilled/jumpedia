from jumpedia.api.interface.schemas.responses.community import (
    CommunityEntityDictT,
    CommunityLimitsDictT,
)
from jumpedia.shared.domain.entities.community import CommunityEntity
from jumpedia.shared.domain.value_objects.community import CommunityLimits


def community_entity_to_dict(entity: CommunityEntity) -> CommunityEntityDictT:
    return {
        "community_id": entity.community_id,
        "name": str(entity.name),
        "default_selected_list_id": entity.default_selected_list_id,
        "created_at": entity.created_at.value,
        "limits": community_limits_to_dict(entity.limits),
    }


def community_limits_to_dict(limits: CommunityLimits) -> CommunityLimitsDictT:
    return {
        "community_list_count_max": limits.community_list_count_max,
        "list_attribute_count_max": limits.list_attribute_count_max,
        "list_task_count_max": limits.list_task_count_max,
        "attribute_alias_count_max": limits.attribute_alias_count_max,
        "field_slot_count_max": limits.field_slot_count_max,
        "collection_entry_count_max": limits.collection_entry_count_max,
        "collection_entry_alias_count_max": limits.collection_entry_alias_count_max,
    }
