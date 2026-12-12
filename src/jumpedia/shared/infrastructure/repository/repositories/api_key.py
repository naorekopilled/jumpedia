from sqlalchemy import delete

from jumpedia.shared.infrastructure.repository.db.models import ApiKeyModel
from jumpedia.shared.domain.entities.api_key import ApiKeyEntity
from jumpedia.shared.domain.typing.api_key import ApiKeyHash
from jumpedia.shared.domain.typing.user import UserID
from jumpedia.shared.infrastructure.repository.repositories.base import BaseRepository
from jumpedia.shared.infrastructure.repository.dtos.api_key import ApiKeyInsert


class ApiKeyRepository(BaseRepository):
    def exists(self, user_id: UserID) -> bool:
        return self._session.get(ApiKeyModel, user_id) is not None

    def get_by_hash(self, key_hash: ApiKeyHash) -> ApiKeyEntity | None:
        obj = self._session.get(ApiKeyModel, key_hash)

        return None if obj is None else ApiKeyEntity((obj.user_id,), obj.key_hash)

    def create(self, api_key: ApiKeyInsert) -> None:
        self._session.add(
            ApiKeyModel(user_id=api_key.user_id, key_hash=api_key.key_hash)
        )
        self._session.flush()

    def delete(self, user_id: UserID) -> None:
        stmt = delete(ApiKeyModel).where(ApiKeyModel.user_id == user_id)
        self._session.execute(stmt)
        self._session.flush()
