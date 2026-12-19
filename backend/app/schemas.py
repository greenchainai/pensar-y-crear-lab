from typing import Literal, Annotated
from pydantic import BaseModel, Field, ConfigDict, StringConstraints

class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False, str_strip_whitespace=True)

Id = Annotated[str, StringConstraints(min_length=1,max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")]
class ProjectCreate(Strict):
    name: str = Field(min_length=1,max_length=100)
    description: str = Field(default="",max_length=1000)
class Segment(Strict):
    media_id: Id
    start_s: float = Field(ge=0,le=3600)
    end_s: float = Field(gt=0,le=3600)
class Audio(Strict):
    media_id: Id
    gain: float = Field(default=.25,ge=0,le=1)
class Output(Strict):
    preset: Literal["vertical_1080p","vertical_720p","horizontal_720p","square_720p"]="vertical_720p"
    fps: Literal[24,25,30]=30
class PlanCreate(Strict):
    segments: list[Segment] = Field(min_length=1,max_length=20)
    audio: Audio | None = None
    preserve_original_audio: bool = True
    output: Output = Field(default_factory=Output)
class Approval(Strict):
    plan_hash: str = Field(pattern=r"^[0-9a-f]{64}$")
class AIRequest(Strict):
    prompt: str = Field(min_length=5,max_length=2000)
class EditingAIRequest(AIRequest):
    media_ids: list[Id] | None = Field(default=None,min_length=1,max_length=60)
class StudyRequest(Strict):
    title: str = Field(min_length=1,max_length=150)
    objective: str = Field(min_length=5,max_length=1500)
    media_ids: list[Id] = Field(min_length=1,max_length=5)
class Finding(Strict):
    text: str = Field(min_length=1,max_length=1200)
    sources: list[str] = Field(min_length=1,max_length=8)
class StudyResult(Strict):
    summary: str = Field(min_length=1,max_length=2000)
    findings: list[Finding] = Field(max_length=10)
    contradictions: list[str] = Field(max_length=10)
    recommendations: list[str] = Field(max_length=10)
    missing_information: list[str] = Field(max_length=10)
class Scene(Strict):
    number: int = Field(ge=1,le=12)
    duration_s: int = Field(ge=1,le=60)
    purpose: str = Field(min_length=1,max_length=300)
    action: str = Field(min_length=1,max_length=600)
    dialogue: str = Field(max_length=300)
    prompt: str = Field(min_length=1,max_length=1500)
class Manifest(Strict):
    title: str = Field(min_length=1,max_length=150)
    format: Literal["9:16","16:9","1:1"]
    language: str = Field(min_length=2,max_length=20)
    continuity: str = Field(min_length=1,max_length=1000)
    scenes: list[Scene] = Field(min_length=1,max_length=12)
