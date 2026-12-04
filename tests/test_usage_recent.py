import uuid
from datetime import UTC, datetime

import pytest
import httpx
from fastapi import FastAPI, HTTPException

from gateway.api.projects import get_recent_project_usage
from gateway.auth.dependencies import require_project_member
from gateway.db.models import UsageRecord, UsageStatus, User
from gateway.db.session import get_db
from gateway.api.projects import router as projects_router
from gateway.schemas.usage import UsageRecordPage


class _Rows:
    def __init__(self, rows):
        self._rows = rows

    def all(self):
        return self._rows


class _DB:
    query = None

    async def scalar(self, _query):
        return 1

    async def execute(self, query):
        self.query = query
        return _Rows([(self.row, "Groq")])


@pytest.mark.asyncio
async def test_recent_usage_is_project_scoped_and_excludes_raw_error_text():
    project_id = uuid.uuid4()
    row = UsageRecord(
        id=uuid.uuid4(),
        request_id=uuid.uuid4(),
        organization_id=uuid.uuid4(),
        team_id=uuid.uuid4(),
        project_id=project_id,
        api_key_id=uuid.uuid4(),
        provider_id=uuid.uuid4(),
        model_name="gpt-test",
        status=UsageStatus.error,
        error_message="upstream exploded with prompt and secret material",
        latency_ms=31,
        created_at=datetime.now(UTC),
    )
    db = _DB()
    db.row = row
    user = User(
        id=uuid.uuid4(),
        email="demo@example.com",
        hashed_password="not-used",
        full_name="Demo",
        is_active=True,
        is_superuser=False,
    )

    result = await get_recent_project_usage(
        project_id, db=db, user=user, status_filter=None, since=None, until=None, limit=1, offset=25
    )
    response = UsageRecordPage.model_validate(result)

    assert response.total == 1
    assert response.items[0].model_name == "gpt-test"
    assert response.items[0].provider_name == "Groq"
    assert response.items[0].error_code == "request_failed"
    assert not hasattr(response.items[0], "error_message")
    assert response.limit == 1
    assert response.offset == 25
    assert db.query._limit_clause.value == 1
    assert db.query._offset_clause.value == 25


@pytest.mark.asyncio
async def test_recent_usage_endpoint_rejects_users_without_project_access():
    app = FastAPI()
    app.include_router(projects_router)

    async def deny_project_access():
        raise HTTPException(status_code=403, detail="Project membership required")

    async def unused_db():
        yield None

    app.dependency_overrides[require_project_member] = deny_project_access
    app.dependency_overrides[get_db] = unused_db
    project_id = uuid.uuid4()

    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.get(f"/projects/{project_id}/usage/recent")

    assert response.status_code == 403
