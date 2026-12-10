lazy from jumpedia.domain.entities.attribute import AttributeEntity
lazy from jumpedia.domain.entities.community import CommunityEntity
lazy from jumpedia.domain.entities.list import ListEntity
lazy from jumpedia.domain.entities.task import TaskEntity
lazy from jumpedia.domain.entities.user import UserEntity

type NamedEntityT = (
    AttributeEntity | CommunityEntity | ListEntity | TaskEntity | UserEntity
)
