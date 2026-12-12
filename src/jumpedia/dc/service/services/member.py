import typing as t
from dataclasses import dataclass

from jumpedia.shared.domain.entities.community import CommunityEntity
from jumpedia.shared.domain.entities.list import ListEntity
from jumpedia.shared.domain.entities.member import MemberEntity
from jumpedia.shared.domain.entities.user import UserEntity
from jumpedia.shared.domain.enums.rank import CommunityRank, ServerRank
from jumpedia.shared.domain.sentinels.default import CTX_DEFAULT
from jumpedia.shared.domain.sentinels.unknown import UNKNOWN
from jumpedia.shared.domain.typing.member import ActorMemberEntity
from jumpedia.shared.domain.typing.user import ActorUserEntity
from jumpedia.shared.domain.value_objects.member import SameUserAndMember
from jumpedia.shared.service.ctx.protocols import GenericServiceContextT, ServerContextT
from jumpedia.shared.service.ctx.types import (
    GenericCommunityLookupT,
    GenericListLookupT,
    GenericUserLookupT,
    NoDefaultGenericUserLookupT,
)
from jumpedia.dc.service.dtos.member import (
    CommunityRankEdited,
    MemberCreationData,
    MemberInfo,
    SelectedListEdited,
    UserAndMemberInfo,
)
from jumpedia.shared.infrastructure.repository.dtos.member import MemberInsert
from jumpedia.shared.infrastructure.repository.repositories.list import ListRepository
lazy from jumpedia.dc.service.services.internal.permission import (
    PermissionService,
)
lazy from jumpedia.shared.infrastructure.repository.repositories.member import MemberRepository


@dataclass(frozen=True, slots=True, eq=False)
class MemberService[
    CtxUserLookupT,
    CtxCommunityLookupT,
    CtxListLookupT,
]:
    _ctx: GenericServiceContextT[
        CtxUserLookupT,
        CtxCommunityLookupT,
        CtxListLookupT,
    ]
    _member_repository: MemberRepository

    _member_access_service: MemberAccessService
    _permission_service: PermissionService

    def edit_community_rank(
        self,
        user_lookup: NoDefaultGenericUserLookupT[CtxUserLookupT],
        community_lookup: GenericCommunityLookupT[CtxCommunityLookupT],
        community_rank: CommunityRank,
    ) -> CommunityRankEdited:
        actor_user, _, actor_member = self._ctx.user_community_member(
            CTX_DEFAULT, community_lookup
        )

        target_user, _, target_member = self._ctx.user_community_member(
            user_lookup, community_lookup
        )

        self._permission_service.ensure_actor_member_can_set_community_rank_for_target_member(
            actor_user=actor_user,
            actor_member=actor_member,
            target_member=target_member,
            community_rank=community_rank,
        )

        updated_member = self._member_repository.update_community_rank(
            target_member.member_id, community_rank
        )

        return CommunityRankEdited(
            SameUserAndMember(target_user, target_member),
            SameUserAndMember(target_user, updated_member),
        )

    def edit_selected_list(
        self,
        user_lookup: GenericUserLookupT[CtxUserLookupT],
        community_lookup: GenericCommunityLookupT[CtxCommunityLookupT],
        list_lookup: GenericListLookupT[CtxListLookupT] | None,
    ) -> SelectedListEdited:
        target_user: UserEntity
        lst: ListEntity | None

        if list_lookup is None:
            lst = None
            target_user, community = self._ctx.user_community(
                user_lookup, community_lookup
            )
        else:
            target_user, community, _, lst = self._ctx.user_community_member_list(
                user_lookup, community_lookup, list_lookup
            )

        del user_lookup

        target_member = self._member_access_service.get_target_member_if_actor_member_is_permitted_to_act_for_others(
            target_user, community
        )

        updated_member = self._member_repository.update_selected_list(
            target_member.member_id,
            None if lst is None else lst.list_id,
        )

        return SelectedListEdited(
            SameUserAndMember(target_user, target_member),
            SameUserAndMember(target_user, updated_member),
            lst,
        )


@dataclass(frozen=True, slots=True, eq=False)
class MemberQueryService[
    CtxUserLookupT,
    CtxCommunityLookupT,
    CtxListLookupT,
]:
    _ctx: GenericServiceContextT[
        CtxUserLookupT,
        CtxCommunityLookupT,
        CtxListLookupT,
    ]

    _list_repository: ListRepository

    def get_user_and_member_info(
        self,
        user_lookup: GenericUserLookupT[CtxUserLookupT],
        community_lookup: GenericCommunityLookupT[CtxCommunityLookupT],
    ) -> UserAndMemberInfo:
        user = self._ctx.user(user_lookup)

        del user_lookup

        server_rank: ServerRank | UNKNOWN = (
            UNKNOWN
            if not isinstance(self._ctx, ServerContextT)
            else self._ctx.server_rank()
        )

        community = self._ctx.community(community_lookup, optional=True)

        member_info: MemberInfo | None = None

        if community is not None:
            member = self._ctx.member(user, community, optional=True)

            if member is not None:
                selected_list = (
                    None
                    if member.selected_list_id is None
                    else self._list_repository.get_by_id(member.selected_list_id)
                )
                member_info = MemberInfo(SameUserAndMember(user, member), selected_list)

        return UserAndMemberInfo(
            user,
            server_rank,
            member_info,
        )


@dataclass(frozen=True, slots=True, eq=False)
class MemberAccessService[
    CtxUserLookupT,
    CtxCommunityLookupT,
    CtxListLookupT,
]:
    _ctx: GenericServiceContextT[
        CtxUserLookupT,
        CtxCommunityLookupT,
        CtxListLookupT,
    ]

    _permission_service: PermissionService

    @t.overload
    def get_target_member_if_actor_member_is_permitted_to_act_for_others(
        self,
        target_user: ActorUserEntity,
        community: CommunityEntity,
    ) -> ActorMemberEntity: ...

    @t.overload
    def get_target_member_if_actor_member_is_permitted_to_act_for_others(
        self,
        target_user: UserEntity,
        community: CommunityEntity,
    ) -> MemberEntity: ...

    def get_target_member_if_actor_member_is_permitted_to_act_for_others(
        self,
        target_user: UserEntity,
        community: CommunityEntity,
    ) -> MemberEntity:
        actor_user = self._ctx.user(CTX_DEFAULT)
        target_member = self._ctx.member(target_user, community)

        # Target user is actor
        if target_user == actor_user:
            t.assert_type(target_member, MemberEntity)
            target_member = t.cast(ActorMemberEntity, target_member)

            return target_member

        self._permission_service.ensure_actor_can_act_for_other_members(
            SameUserAndMember(actor_user, self._ctx.member(actor_user, community))
        )

        return target_member


@dataclass(frozen=True, slots=True, eq=False)
class MemberExistenceService:
    _member_repository: MemberRepository

    def get_or_create(
        self,
        member: MemberCreationData,
        *,
        overwrite_community_rank: bool = False,
        overwrite_selected_list: bool = False,
    ) -> MemberEntity:
        existing = self._member_repository.get_by_user_id_and_community_id(
            member.user_id, member.community_id
        )

        if existing is None:
            return self._member_repository.create(
                MemberInsert(
                    member.user_id,
                    member.community_id,
                    member.community_rank,
                    member.selected_list_id,
                )
            )

        if not overwrite_community_rank and not overwrite_selected_list:
            return existing

        new = MemberEntity(
            (existing.member_id,),
            existing.user_id,
            existing.community_id,
            member.community_rank
            if overwrite_community_rank
            else existing.community_rank,
            (
                member.selected_list_id
                if overwrite_selected_list
                else existing.selected_list_id
            ),
        )

        del existing

        return self._member_repository.update(new)
