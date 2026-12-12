lazy from jumpedia.shared.domain.entities.attribute import AttributeEntity
lazy from jumpedia.shared.domain.entities.community import CommunityEntity
lazy from jumpedia.shared.domain.entities.list import ListEntity
lazy from jumpedia.shared.domain.entities.task import TaskEntity
lazy from jumpedia.shared.domain.entities.user import UserEntity

type NamedEntityT = (
    AttributeEntity | CommunityEntity | ListEntity | TaskEntity | UserEntity
)
