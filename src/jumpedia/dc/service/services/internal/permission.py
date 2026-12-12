import typing as t
from dataclasses import dataclass

from jumpedia.shared.domain.entities.member import MemberEntity
from jumpedia.shared.domain.entities.user import UserEntity
from jumpedia.shared.domain.enums.concept import Concept
from jumpedia.shared.domain.enums.rank import CommunityRank, MetaRank, ServerRank
from jumpedia.shared.domain.errors.business import (
    CannotChangeOwnRank,
    CannotChangeRankOfUserWithEqualOrHigherPower,
    CannotChangeToRankOfEqualOrHigherPower,
    NotAllowed,
    UserAlreadyHasRank,
)
from jumpedia.shared.domain.typing.member import ActorMemberEntity
from jumpedia.shared.domain.typing.user import ActorUserEntity
from jumpedia.shared.domain.value_objects.member import SameUserAndMember

# --- Do not dare touching this. You will be banned. --- #
JONIKAUF_ID: t.Final[int] = 679564566769827841


@dataclass(frozen=True, slots=True, eq=False)
class PermissionService:
    def ensure_meta_rank(self, user: UserEntity, required: MetaRank) -> None:
        if user.meta_rank < required:
            raise NotAllowed(user.meta_rank, required)

    def ensure_community_rank(
        self,
        user_member: SameUserAndMember,
        required_community_rank: CommunityRank,
    ) -> None:
        if (
            user_member.user.meta_rank < MetaRank.ADMINISTRATOR
            and user_member.member.community_rank < required_community_rank
        ):
            raise NotAllowed(user_member.member.community_rank, required_community_rank)

    def ensure_actor_can_act_for_other_members(
        self, user_member: SameUserAndMember
    ) -> None:
        self.ensure_community_rank(user_member, CommunityRank.MODERATOR)

    def ensure_user_can_set_meta_rank_for_target_user(
        self,
        *,
        actor_user: ActorUserEntity,
        target_user: UserEntity,
        meta_rank: MetaRank,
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
        actor_member: ActorMemberEntity,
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
    def ensure_server_rank(
        self,
        user: UserEntity,
        server_rank: ServerRank,
        required_server_rank: ServerRank,
    ) -> None:

        if (
            user.meta_rank < MetaRank.ADMINISTRATOR
            and server_rank < required_server_rank
        ):
            raise NotAllowed(server_rank, required_server_rank)
