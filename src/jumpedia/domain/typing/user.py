import typing as t

from jumpedia.domain.entities.user import UserEntity
lazy from jumpedia.domain.typing.common import ID
lazy from jumpedia.domain.value_objects.user import UserNameStr

UserID = t.NewType("UserID", ID)

UserMemberEntity = t.NewType("UserMemberEntity", UserEntity)


class UserCreationDataT(t.Protocol):
    @property
    def user_id(self) -> UserID: ...

    @property
    def name(self) -> UserNameStr: ...
