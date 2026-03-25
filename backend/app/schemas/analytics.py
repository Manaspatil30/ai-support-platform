from pydantic import BaseModel


class AnalyticsOverviewResponse(BaseModel):
    question_volume: int
    unresolved_queries: int
    positive_feedback: int
    negative_feedback: int
    average_latency_ms: float
