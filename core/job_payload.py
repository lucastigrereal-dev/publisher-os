"""
Publisher OS — Job Payload padronizado
Formato único que viaja de CLI → API → LangGraph → skills.
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum
import uuid


class QualityMode(str, Enum):
    LOW_COST = "LOW_COST"
    BALANCED = "BALANCED"
    PREMIUM = "PREMIUM"


class JobType(str, Enum):
    YOUTUBE_TO_SHORTS = "youtube_to_shorts"
    CAROUSEL = "carousel"
    COPY_MULTI = "copy_multi"
    REEL_FROM_SCRATCH = "reel_from_scratch"
    REPOST = "repost"
    IDEIA_MULTIFORMATO = "ideia_multiformato"
    YT_PARA_ECOSSISTEMA = "yt_para_ecossistema"
    REAPROVEITAMENTO = "reaproveitamento"
    BRIEF_30_DIAS = "brief_30_dias"
    CUSTOM = "custom"


class JobStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    WAITING_APPROVAL = "waiting_approval"
    APPROVED = "approved"
    DONE = "done"
    FAILED = "failed"


class JobPayload(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    type: JobType
    topic: Optional[str] = None
    input_url: Optional[str] = None
    platforms: List[str] = Field(default=["instagram"])
    quality_mode: QualityMode = QualityMode.BALANCED
    num_outputs: int = 1
    client_id: str = "familia_tigre"
    deadline: Optional[datetime] = None
    metadata: Optional[Dict[str, Any]] = None
    status: JobStatus = JobStatus.PENDING
    created_at: datetime = Field(default_factory=datetime.utcnow)
    estimated_cost: float = 0.0
    actual_cost: float = 0.0
    outputs: List[str] = Field(default=[])
    error: Optional[str] = None

    class Config:
        use_enum_values = True


class JobStep(BaseModel):
    job_id: str
    step_name: str
    skill_name: str
    model_used: Optional[str] = None
    status: JobStatus = JobStatus.PENDING
    input_data: Optional[Dict[str, Any]] = None
    output_data: Optional[Dict[str, Any]] = None
    cost: float = 0.0
    latency_sec: float = 0.0
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    error: Optional[str] = None
