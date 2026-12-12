import typing as t

from jumpedia.shared.domain.entities.user import UserEntity
lazy from jumpedia.shared.domain.typing.common import ID
lazy from jumpedia.shared.domain.value_objects.user import UserNameStr

UserID = t.NewType("UserID", ID)

ActorUserEntity = t.NewType("ActorUserEntity", UserEntity)


class UserCreationDataT(t.Protocol):
    @property
    def user_id(self) -> UserID: ...

    @property
    def name(self) -> UserNameStr: ...
