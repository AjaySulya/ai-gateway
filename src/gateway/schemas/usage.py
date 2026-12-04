from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class UsageSummary(BaseModel):
    total_requests: int
    success_count: int
    error_count: int
    total_cost_usd: float
    total_input_tokens: int
    total_output_tokens: int


class UsageRecordRead(BaseModel):
    """Safe usage fields for the console; excludes prompts, responses, and raw errors."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    request_id: UUID
    created_at: datetime
    status: str
    provider_id: UUID | None
    provider_name: str | None
    model_name: str
    latency_ms: int | None
    input_tokens: int | None
    output_tokens: int | None
    total_tokens: int | None
    cost_usd: float | None
    error_code: str | None


class UsageRecordPage(BaseModel):
    items: list[UsageRecordRead]
    total: int
    limit: int
    offset: int
