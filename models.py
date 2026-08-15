"""Pydantic 数据模型定义。"""
from typing import List, Optional
from pydantic import BaseModel


class Paper(BaseModel):
    title: str
    url: str
    venue: str = ""
    year: str = ""
    role: str = ""  # 第一作者 / 共同一作 / 通讯作者 / 核心作者


class Repo(BaseModel):
    name: str
    url: str
    role: str = ""  # Owner / Maintainer / Core Contributor
    stars: Optional[int] = None


class Evidence(BaseModel):
    id: str
    type: str  # Paper / GitHub / Institution / Blog / ...
    source: str
    evidence: str
    url: str = ""


class Scores(BaseModel):
    research_originality: float = 0   # 20
    academic_impact: float = 0        # 20
    code_engineering_impact: float = 0  # 20
    open_source_community_impact: float = 0  # 10
    future_potential: float = 0       # 15
    hiring_fit: float = 0             # 10
    evidence_quality: float = 0       # 5


class Candidate(BaseModel):
    id: str
    name: str
    institution: str
    position: str
    region: str
    career_stage: str
    directions: List[str]
    contact: dict = {}
    one_liner: str = ""
    academic_contribution: str = ""
    papers: List[Paper] = []
    code_contribution: str = ""
    repos: List[Repo] = []
    open_source_community: str = ""
    scores: Scores
    evidence_chain: List[Evidence] = []
    confidence: str = "中"  # 高 / 中 / 低
    freshness: str = ""


class CandidateOut(Candidate):
    """带计算结果的候选人（总分、推荐等级、优先级、潜力星级）。"""
    total: float = 0
    level: str = ""        # A+ / A / B / C
    priority: str = ""     # P0 / P1 / P2 / P3
    potential_stars: str = ""  # ★★★★★
