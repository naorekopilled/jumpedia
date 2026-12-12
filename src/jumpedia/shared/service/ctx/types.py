import typing as t

from ty_extensions import Intersection, Not

from jumpedia.shared.domain.sentinels.default import CTX_DEFAULT
lazy from jumpedia.api.service import ctx as api_ctx
lazy from jumpedia.dc.service import ctx as discord_ctx

type GenericUserLookupT[T = t.Never] = Intersection[api_ctx.UserLookupT, discord_ctx.UserLookupT] | T
type GenericCommunityLookupT[T = t.Never] = (
    Intersection[api_ctx.CommunityLookupT, discord_ctx.CommunityLookupT] | T
)
type GenericListLookupT[T = t.Never] = Intersection[api_ctx.ListLookupT, discord_ctx.ListLookupT] | T

type NoDefaultGenericUserLookupT[T = t.Never] = Intersection[
    GenericUserLookupT[T], Not[CTX_DEFAULT]
]
type NoDefaultGenericCommunityLookupT[T = t.Never] = Intersection[
    GenericCommunityLookupT[T], Not[CTX_DEFAULT]
]
type NoDefaultGenericListLookupT[T = t.Never] = Intersection[
    GenericListLookupT[T], Not[CTX_DEFAULT]
]


type AnyServiceContextT = api_ctx.ServiceContext | discord_ctx.ServiceContext
