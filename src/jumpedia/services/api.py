import typing as t
from dataclasses import dataclass

from jumpedia.domain.entities.user import UserEntity
from jumpedia.domain.enums.rank import MetaRank
from jumpedia.domain.errors.business import (
    UserAlreadyHasApiKey,
    UserDoesNotHaveApiKey,
)
from jumpedia.domain.sentinels.default import CTX_DEFAULT
from jumpedia.domain.value_objects.api_key import NakedApiKey
from jumpedia.repositories.dtos.api_key import ApiKeyInsert
from jumpedia.services.contexts.typing import GenericServiceContextT
lazy from jumpedia.repositories.api_key import ApiKeyRepository
lazy from jumpedia.services.internal.permission import PermissionService


@dataclass(frozen=True, slots=True, eq=False)
class ApiService:
    _ctx: GenericServiceContextT[t.Never, t.Never, t.Never]

    _api_key_repository: ApiKeyRepository

    _permission_service: PermissionService

    def create_key(
        self,
    ) -> tuple[UserEntity, NakedApiKey]:
        user = self._get_user_if_permitted()

        # Replacing a key would break every program using it
        if self._api_key_repository.exists(user.user_id):
            raise UserAlreadyHasApiKey(user)

        api_key = NakedApiKey.generate()

        self._api_key_repository.create(ApiKeyInsert(user.user_id, api_key.hash))

        return (user, api_key)

    def delete_key(
        self,
    ) -> UserEntity:
        user = self._get_user_if_permitted()

        if not self._api_key_repository.exists(user.user_id):
            raise UserDoesNotHaveApiKey(user)

        self._api_key_repository.delete(user.user_id)

        return user

    def _get_user_if_permitted(
        self,
    ) -> UserEntity:
        self._permission_service.ensure_meta_rank(
            self._ctx.user(CTX_DEFAULT), MetaRank.ADMINISTRATOR
        )

        return self._ctx.user(CTX_DEFAULT)
