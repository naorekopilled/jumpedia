from sqlalchemy import delete

from jumpedia.db.models import ApiKeyModel
from jumpedia.domain.entities.api_key import ApiKeyEntity
from jumpedia.domain.typing.api_key import ApiKeyHash
from jumpedia.domain.typing.user import UserID
from jumpedia.repositories.base import BaseRepository
from jumpedia.repositories.dtos.api_key import ApiKeyInsert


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
