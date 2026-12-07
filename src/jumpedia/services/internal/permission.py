import typing as t
from dataclasses import dataclass

from jumpedia.domain.entities.member import MemberEntity
from jumpedia.domain.entities.user import UserEntity
from jumpedia.domain.enums.concept import Concept
from jumpedia.domain.enums.rank import CommunityRank, MetaRank, ServerRank
from jumpedia.domain.errors.business import (
    CannotChangeOwnRank,
    CannotChangeRankOfUserWithEqualOrHigherPower,
    CannotChangeToRankOfEqualOrHigherPower,
    NotAllowed,
    NotInServer,
    UserAlreadyHasRank,
)
from jumpedia.domain.sentinels.default import CTX_DEFAULT
from jumpedia.domain.typing.user import UserID
from jumpedia.domain.value_objects.community import CommunityNameStr
from jumpedia.services.contexts import DiscordServiceContext, UserMemberServiceContextT
from jumpedia.services.dtos.user import BasicUserData

# --- Do not dare touching this. You will be banned. --- #
JONIKAUF_ID: t.Final[int] = 679564566769827841


@dataclass(frozen=True, slots=True, eq=False)
class PermissionService:
    def ensure_meta_rank(self, user: UserEntity, required: MetaRank) -> None:
        if user.meta_rank < required:
            raise NotAllowed(user.meta_rank, required)

    def ensure_community_rank(
        self,
        user: UserEntity,
        member: MemberEntity,
        required_community_rank: CommunityRank,
    ) -> None:
        if (
            user.meta_rank < MetaRank.ADMINISTRATOR
            and member.community_rank < required_community_rank
        ):
            raise NotAllowed(member.community_rank, required_community_rank)

    def ensure_actor_can_act_for_other_members(
        self, user: UserEntity, member: MemberEntity
    ) -> None:
        self.ensure_community_rank(user, member, CommunityRank.MODERATOR)

    def ensure_user_can_set_meta_rank_for_target_user(
        self, *, actor_user: UserEntity, target_user: UserEntity, meta_rank: MetaRank
    ) -> None:
        # This is so Joni can give himself the Owner Rank.
        # This is the only exception EVER, but really nice to have for development.
        if target_user.user_id == JONIKAUF_ID and actor_user.user_id == JONIKAUF_ID:
            return

        if actor_user == target_user:
            raise CannotChangeOwnRank()

        if actor_user.meta_rank <= target_user.meta_rank:
            raise CannotChangeRankOfUserWithEqualOrHigherPower(
                actor_user.meta_rank, target_user.meta_rank
            )

        if actor_user.meta_rank <= meta_rank:
            raise CannotChangeToRankOfEqualOrHigherPower(
                actor_user.meta_rank, meta_rank
            )

        if target_user.meta_rank == meta_rank:
            raise UserAlreadyHasRank(Concept.USER)

    def ensure_actor_member_can_set_community_rank_for_target_member(
        self,
        *,
        actor_user: UserEntity,
        actor_member: MemberEntity,
        target_member: MemberEntity,
        community_rank: CommunityRank,
    ) -> None:
        if actor_member == target_member:
            raise CannotChangeOwnRank()

        # Meta Admins are more powerful
        if actor_user.meta_rank < MetaRank.ADMINISTRATOR:
            if actor_member.community_rank <= target_member.community_rank:
                raise CannotChangeRankOfUserWithEqualOrHigherPower(
                    actor_member.community_rank, target_member.community_rank
                )

            if actor_member.community_rank <= community_rank:
                raise CannotChangeToRankOfEqualOrHigherPower(
                    actor_member.community_rank, community_rank
                )

        if target_member.community_rank == community_rank:
            raise UserAlreadyHasRank(Concept.MEMBER)


@dataclass(frozen=True, slots=True, eq=False)
class ServerPermissionService:
    _ctx: DiscordServiceContext

    def ensure_server_rank(self, *, required_server_rank: ServerRank) -> None:
        server_rank = self._ctx._server_rank

        if (
            self._ctx._user.meta_rank < MetaRank.ADMINISTRATOR
            and server_rank < required_server_rank
        ):
            raise NotAllowed(server_rank, required_server_rank)
