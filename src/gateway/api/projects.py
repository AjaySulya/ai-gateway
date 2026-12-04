import uuid
import re
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from gateway.auth.dependencies import (
    require_project_access,
    require_project_member,
    require_team_access,
    require_team_member,
)
from gateway.db.models import Agent, Project, Provider, Team, UsageRecord, UsageStatus, User
from gateway.db.session import get_db
from gateway.policy.resolution import resolve_effective_policy
from gateway.policy.schemas import EffectivePolicy
from gateway.rate_limit.enforcement import get_rate_limit_status
from gateway.schemas.project import ProjectCreate, ProjectRead, ProjectUpdate
from gateway.schemas.rate_limit import RateLimitStatus
from gateway.schemas.usage import UsageRecordPage, UsageRecordRead, UsageSummary

router = APIRouter(tags=["projects"])


@router.post(
    "/teams/{team_id}/projects", response_model=ProjectRead, status_code=status.HTTP_201_CREATED
)
async def create_project(
    team_id: uuid.UUID,
    payload: ProjectCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_team_access),
):
    project = Project(team_id=team_id, name=payload.name, slug=payload.slug)
    db.add(project)
    await db.commit()
    await db.refresh(project)
    return project


@router.patch("/projects/{project_id}", response_model=ProjectRead)
async def update_project(
    project_id: uuid.UUID,
    payload: ProjectUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_project_access),
):
    project = await db.get(Project, project_id)
    if project is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Project not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(project, field, value)
    await db.commit()
    await db.refresh(project)
    return project


@router.get("/teams/{team_id}/projects", response_model=list[ProjectRead])
async def list_projects(
    team_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_team_member),
):
    result = await db.execute(select(Project).where(Project.team_id == team_id))
    return result.scalars().all()


@router.get("/projects/{project_id}", response_model=ProjectRead)
async def get_project(
    project_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_project_member),
):
    project = await db.get(Project, project_id)
    if project is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Project not found")
    return project


@router.get("/projects/{project_id}/effective-policy", response_model=EffectivePolicy)
async def get_effective_policy(
    project_id: uuid.UUID,
    agent_id: uuid.UUID | None = None,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_project_access),
):
    """Debug/verification endpoint for Phase 3 - shows exactly what
    /v1/chat/completions computes internally before checking a model against
    it, without needing a live API key or a provider call to see it."""
    project = await db.get(Project, project_id)
    team = await db.get(Team, project.team_id)

    if agent_id is not None:
        agent = await db.get(Agent, agent_id)
        if agent is None or agent.project_id != project_id:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST, "agent_id does not belong to this project"
            )

    return await resolve_effective_policy(db, team.organization_id, team.id, project_id, agent_id)


@router.get("/projects/{project_id}/usage", response_model=UsageSummary)
async def get_project_usage(
    project_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_project_access),
):
    """Cumulative, all-time totals for this project - the same numbers
    Phase 5's budget check (usage/budgets.py) computes internally, made
    visible without needing to query Postgres directly."""
    result = await db.execute(
        select(
            func.count(UsageRecord.id),
            func.count(UsageRecord.id).filter(UsageRecord.status == UsageStatus.success),
            func.count(UsageRecord.id).filter(UsageRecord.status == UsageStatus.error),
            func.coalesce(func.sum(UsageRecord.cost_usd), 0),
            func.coalesce(func.sum(UsageRecord.input_tokens), 0),
            func.coalesce(func.sum(UsageRecord.output_tokens), 0),
        ).where(UsageRecord.project_id == project_id)
    )
    total, success, error, cost, input_tokens, output_tokens = result.one()
    return UsageSummary(
        total_requests=total,
        success_count=success,
        error_count=error,
        total_cost_usd=float(cost),
        total_input_tokens=int(input_tokens),
        total_output_tokens=int(output_tokens),
    )


@router.get("/projects/{project_id}/usage/recent", response_model=UsageRecordPage)
async def get_recent_project_usage(
    project_id: uuid.UUID,
    status_filter: UsageStatus | None = Query(default=None, alias="status"),
    since: datetime | None = None,
    until: datetime | None = None,
    limit: int = Query(default=25, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_project_member),
):
    """Paginated, project-authorized request metadata; never exposes prompts or raw errors."""
    if since is not None and until is not None and since > until:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "since must be before until")
    filters = [UsageRecord.project_id == project_id]
    if status_filter is not None:
        filters.append(UsageRecord.status == status_filter)
    if since is not None:
        filters.append(UsageRecord.created_at >= since)
    if until is not None:
        filters.append(UsageRecord.created_at <= until)
    total = await db.scalar(select(func.count(UsageRecord.id)).where(*filters)) or 0
    result = await db.execute(
        select(UsageRecord, Provider.name)
        .outerjoin(Provider, Provider.id == UsageRecord.provider_id)
        .where(*filters)
        .order_by(UsageRecord.created_at.desc(), UsageRecord.id.desc())
        .limit(limit)
        .offset(offset)
    )
    rows = result.all()
    items = []
    for row, provider_name in rows:
        # Stored error details can include upstream text. Return only a safe category.
        raw = row.error_message or ""
        match = re.match(r"([a-z][a-z0-9_]{0,40}):", raw)
        error_code = match.group(1) if match else ("request_failed" if raw else None)
        items.append(
            {
                "id": row.id,
                "request_id": row.request_id,
                "created_at": row.created_at,
                "status": row.status.value,
                "provider_id": row.provider_id,
                "provider_name": provider_name,
                "model_name": row.model_name,
                "latency_ms": row.latency_ms,
                "input_tokens": row.input_tokens,
                "output_tokens": row.output_tokens,
                "total_tokens": row.total_tokens,
                "cost_usd": row.cost_usd,
                "error_code": error_code,
            }
        )
    return UsageRecordPage(items=items, total=total, limit=limit, offset=offset)


@router.get(
    "/projects/{project_id}/usage/recent/{request_id}",
    response_model=UsageRecordRead,
)
async def get_recent_project_usage_detail(
    project_id: uuid.UUID,
    request_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_project_member),
):
    result = await db.execute(
        select(UsageRecord, Provider.name)
        .outerjoin(Provider, Provider.id == UsageRecord.provider_id)
        .where(
            UsageRecord.project_id == project_id,
            UsageRecord.request_id == request_id,
        )
    )
    record = result.first()
    if record is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Request record not found")
    row, provider_name = record
    raw = row.error_message or ""
    match = re.match(r"([a-z][a-z0-9_]{0,40}):", raw)
    return {
        "id": row.id,
        "request_id": row.request_id,
        "created_at": row.created_at,
        "status": row.status.value,
        "provider_id": row.provider_id,
        "provider_name": provider_name,
        "model_name": row.model_name,
        "latency_ms": row.latency_ms,
        "input_tokens": row.input_tokens,
        "output_tokens": row.output_tokens,
        "total_tokens": row.total_tokens,
        "cost_usd": row.cost_usd,
        "error_code": match.group(1) if match else ("request_failed" if raw else None),
    }


@router.get("/projects/{project_id}/rate-limit-status", response_model=list[RateLimitStatus])
async def get_project_rate_limit_status(
    project_id: uuid.UUID,
    agent_id: uuid.UUID | None = None,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_project_access),
):
    """Every level with a configured rate_limit_rpm and its current
    one-minute-window count - read-only, doesn't consume a request slot."""
    project = await db.get(Project, project_id)
    team = await db.get(Team, project.team_id)

    if agent_id is not None:
        agent = await db.get(Agent, agent_id)
        if agent is None or agent.project_id != project_id:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST, "agent_id does not belong to this project"
            )

    return await get_rate_limit_status(db, team.organization_id, team.id, project_id, agent_id)
