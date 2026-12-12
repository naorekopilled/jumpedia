from dataclasses import dataclass

from jumpedia.shared.domain.typing.user import UserID


@dataclass(frozen=True, slots=True)
class ApiKeyInsert:
    user_id: UserID
    key_hash: bytes
