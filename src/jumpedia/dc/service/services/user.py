import typing as t
from dataclasses import dataclass

from jumpedia.shared.domain.entities.user import UserEntity
from jumpedia.shared.domain.enums.rank import MetaRank
from jumpedia.shared.domain.sentinels.default import CTX_DEFAULT
from jumpedia.dc.service.dtos.user import (
    BasicUserData,
    MetaRankEdited,
    UserData,
)
from jumpedia.shared.service.ctx.protocols import GenericServiceContextT
from jumpedia.shared.infrastructure.repository.dtos.user import UserInsert
lazy from jumpedia.dc.service.services.internal.permission import (
    PermissionService,
)
lazy from jumpedia.shared.infrastructure.repository.repositories.user import UserRepository


@dataclass(frozen=True, slots=True, eq=False)
class UserService:
    _ctx: GenericServiceContextT[t.Never, t.Never, t.Never]

    _user_repository: UserRepository

    _permission_service: PermissionService
    _user_existence_server: UserExistenceService

    def edit_meta_rank(
        self, user: BasicUserData, meta_rank: MetaRank
    ) -> MetaRankEdited:
        target_user = self._user_existence_server.get_or_create(
            UserData(user.user_id, user.name)
        )

        self._permission_service.ensure_user_can_set_meta_rank_for_target_user(
            actor_user=self._ctx.user(CTX_DEFAULT),
            target_user=target_user,
            meta_rank=meta_rank,
        )

        updated_user = self._user_repository.update_meta_rank(
            target_user.user_id, meta_rank
        )

        return MetaRankEdited(target_user, updated_user)


@dataclass(frozen=True, slots=True, eq=False)
class UserExistenceService:
    _user_repository: UserRepository

    def get_or_create(
        self,
        user: UserData,
        *,
        overwrite_name: bool = True,
        overwrite_rank: bool = False,
    ) -> UserEntity:
        existing = self._user_repository.get_by_user_id(user.user_id)

        if existing is None:
            return self._user_repository.create(
                UserInsert(user.user_id, user.name, user.meta_rank)
            )

        if not overwrite_name and not overwrite_rank:
            return existing

        new = UserEntity(
            (user.user_id,),
            user.name if overwrite_name else existing.name,
            user.meta_rank if overwrite_rank else existing.meta_rank,
        )

        del existing

        return self._user_repository.update(new)
