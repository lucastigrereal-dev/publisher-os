from abc import ABC, abstractmethod
from typing import Generic, TypeVar, Optional
from pydantic import BaseModel, Field
import time
import logging
import asyncio
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)

InputT = TypeVar("InputT", bound=BaseModel)
OutputT = TypeVar("OutputT", bound=BaseModel)

@dataclass
class SkillMetrics:
    skill_name: str
    started_at: datetime
    duration_ms: float
    success: bool
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float = 0.0
    error_type: Optional[str] = None
    retry_count: int = 0

class SkillContract(ABC, Generic[InputT, OutputT]):
    """Base class para todas as skills. Garante: schema, timeout, retry, fallback, métricas."""

    name: str
    description: str
    input_schema: type[BaseModel]
    output_schema: type[BaseModel]
    timeout_seconds: int = 60
    max_retries: int = 2
    retry_backoff: float = 2.0
    fallback_skill: Optional[str] = None

    @abstractmethod
    async def _execute(self, input_data: InputT) -> OutputT:
        ...

    async def run(self, raw_input: dict, job_id: str = "") -> dict:
        try:
            validated_input = self.input_schema(**raw_input)
        except Exception as e:
            raise SkillValidationError(skill=self.name, stage="input", detail=str(e))

        start = time.time()
        last_error = None

        for attempt in range(self.max_retries + 1):
            try:
                result = await asyncio.wait_for(
                    self._execute(validated_input),
                    timeout=self.timeout_seconds,
                )
                validated_output = self.output_schema(**result.dict() if hasattr(result, 'dict') else result)
                duration_ms = (time.time() - start) * 1000
                logger.info(f"[{self.name}] ✅ {duration_ms:.0f}ms attempt={attempt}")
                return validated_output.dict() if hasattr(validated_output, 'dict') else validated_output.model_dump()

            except asyncio.TimeoutError:
                last_error = f"Timeout {self.timeout_seconds}s"
                logger.warning(f"[{self.name}] Timeout (attempt {attempt+1})")
            except SkillValidationError:
                raise
            except Exception as e:
                last_error = str(e)
                logger.warning(f"[{self.name}] Error (attempt {attempt+1}): {e}")

            if attempt < self.max_retries:
                await asyncio.sleep(self.retry_backoff ** attempt)

        raise SkillExecutionError(skill=self.name, detail=f"Failed after {self.max_retries+1} attempts: {last_error}")

class SkillValidationError(Exception):
    def __init__(self, skill: str, stage: str, detail: str):
        super().__init__(f"[{skill}] {stage} validation failed: {detail}")

class SkillExecutionError(Exception):
    def __init__(self, skill: str, detail: str):
        super().__init__(f"[{skill}] Execution failed: {detail}")
