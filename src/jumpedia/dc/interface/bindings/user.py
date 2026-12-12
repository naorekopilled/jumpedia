import typing as t

import discord

from jumpedia.shared.domain.sentinels.default import CTX_DEFAULT
from jumpedia.shared.domain.typing.common import ID
from jumpedia.shared.domain.typing.user import UserID
from jumpedia.shared.domain.value_objects.user import UserNameStr
from jumpedia.dc.service.dtos.user import BasicUserData


@t.overload
def user_data(user: discord.User) -> BasicUserData:
    pass


@t.overload
def user_data(user: None) -> CTX_DEFAULT:
    pass


def user_data(user: discord.User | None) -> BasicUserData | CTX_DEFAULT:
    return (
        CTX_DEFAULT
        if user is None
        else BasicUserData(UserID(ID(user.id)), UserNameStr(user.name))
    )
