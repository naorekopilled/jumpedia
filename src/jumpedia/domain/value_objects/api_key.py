import hashlib
import secrets
import typing as t
from dataclasses import dataclass, field

from jumpedia.domain.typing.api_key import ApiKeyHash, ApiKeyString
from jumpedia.domain.typing.member import MemberID
from jumpedia.domain.value_objects.string import Str

_BYTE_COUNT: t.Final[int] = 32


@dataclass(frozen=True, slots=True)
class NakedApiKey:
    """An API key that should never be stored or shared directly.

    It represents an API key that either just got created or input by the user. Only
    the user should store the actual key, while the database only stores its hash."""

    key: ApiKeyString

    @classmethod
    def generate(cls) -> t.Self:
        return cls(ApiKeyString(secrets.token_urlsafe(_BYTE_COUNT)))

    @property
    def hash(self) -> ApiKeyHash:
        return ApiKeyHash(hashlib.sha256(self.key.encode("utf-8")).digest())
