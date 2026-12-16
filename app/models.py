from pydantic import BaseModel, Field
from typing import Literal

class Job(BaseModel):
    id: str
    source: str
    source_key: str
    company: str
    title: str
    description: str = ''
    location: str = ''
    regions: list[str] = Field(default_factory=list)
    areas: list[str] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    modality: Literal['remote','hybrid','onsite','unknown'] = 'unknown'
    remote_scope: str = 'unknown'
    url: str
    published_at: str | None = None
    updated_at: str | None = None
    last_seen: str | None = None
    salary: str | None = None
    demo: bool = False

class Match(BaseModel):
    job: Job
    score: int | None
    matched_skills: list[str]
    skills_not_found: list[str]
