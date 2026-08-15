"""AI 研究员人才雷达 — FastAPI 后端服务（Render 部署版，扁平结构）。

静态前端产物（index.html / index-*.js / index-*.css）与后端代码同目录，
由本服务直接托管；启动：uvicorn main:app --host 0.0.0.0 --port $PORT
"""
import os
from pathlib import Path
from typing import List, Optional
from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from data import CANDIDATES
from models import CandidateOut
from scoring import compute

app = FastAPI(title="AI Research Talent Radar", version="3.0")

# 数字足迹分析系统地址（云端通过环境变量 PROFILE_URL 注入；本地默认 8787 端口）
PROFILE_URL = os.environ.get("PROFILE_URL") or "http://localhost:8787"

# 静态前端产物目录 = 本文件所在目录
DIST = Path(__file__).resolve().parent

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 启动时预计算所有候选人的评分与分级
POOL: List[CandidateOut] = [compute(c) for c in CANDIDATES]
POOL.sort(key=lambda x: x.total, reverse=True)


@app.get("/")
def root():
    dist_index = DIST / "index.html"
    if dist_index.exists():
        return FileResponse(dist_index)
    return {"app": "AI Research Talent Radar", "version": "3.0", "candidates": len(POOL)}


@app.get("/api/meta")
def meta():
    directions = sorted({d for c in POOL for d in c.directions})
    regions = sorted({c.region for c in POOL if c.region})
    levels = ["A+", "A", "B", "C"]
    return {
        "directions": directions,
        "regions": regions,
        "levels": levels,
        "total": len(POOL),
        "profile_url": PROFILE_URL,
        "stats": {
            "A+": sum(1 for c in POOL if c.level == "A+"),
            "A": sum(1 for c in POOL if c.level == "A"),
            "B": sum(1 for c in POOL if c.level == "B"),
            "C": sum(1 for c in POOL if c.level == "C"),
        },
    }


@app.get("/api/candidates", response_model=List[CandidateOut])
def list_candidates(
    q: Optional[str] = Query(None, description="按姓名/机构/方向/一句话评价模糊搜索"),
    direction: Optional[str] = Query(None, description="研究方向过滤"),
    region: Optional[str] = Query(None, description="地区过滤"),
    level: Optional[str] = Query(None, description="推荐等级过滤 A+/A/B/C"),
    min_score: Optional[float] = Query(None, description="最低综合评分"),
    sort: str = Query("total", description="排序字段 total/name"),
):
    result = POOL
    if q:
        kw = q.lower()
        result = [
            c for c in result
            if kw in c.name.lower()
            or kw in c.institution.lower()
            or kw in c.one_liner.lower()
            or any(kw in d.lower() for d in c.directions)
        ]
    if direction:
        result = [c for c in result if direction in c.directions]
    if region:
        result = [c for c in result if c.region == region]
    if level:
        result = [c for c in result if c.level == level]
    if min_score is not None:
        result = [c for c in result if c.total >= min_score]

    if sort == "name":
        result = sorted(result, key=lambda x: x.name)
    else:
        result = sorted(result, key=lambda x: x.total, reverse=True)
    return result


@app.get("/api/candidates/{cid}", response_model=CandidateOut)
def get_candidate(cid: str):
    for c in POOL:
        if c.id == cid:
            return c
    raise HTTPException(status_code=404, detail="Candidate not found")


@app.get("/api/export")
def export(fmt: str = Query("json", description="json / markdown / csv")):
    if fmt == "markdown":
        lines = [
            "| 排名 | 姓名 | 当前机构/身份 | 地区 | 研究方向 | 综合评分 | 推荐等级 | 招聘优先级 | 未来潜力 | 置信度 |",
            "|---:|---|---|---|---|---:|---|---|---|---|",
        ]
        for i, c in enumerate(POOL, 1):
            lines.append(
                f"| {i} | {c.name} | {c.institution} | {c.region} | {'、'.join(c.directions)} "
                f"| {c.total} | {c.level} | {c.priority} | {c.potential_stars} | {c.confidence} |"
            )
        return {"content": "\n".join(lines), "type": "text/markdown"}
    if fmt == "csv":
        rows = ["排名,姓名,机构,地区,研究方向,综合评分,推荐等级,招聘优先级,未来潜力,置信度"]
        for i, c in enumerate(POOL, 1):
            rows.append(
                f'{i},{c.name},{c.institution},{c.region},"{"、".join(c.directions)}",'
                f"{c.total},{c.level},{c.priority},{c.potential_stars},{c.confidence}"
            )
        return {"content": "\n".join(rows), "type": "text/csv"}
    return {"content": [c.model_dump() for c in POOL], "type": "application/json"}


# 兜底静态路由：托管同目录的前端产物（js/css）。必须放在 /api 路由之后。
@app.get("/{fname:path}")
def static_files(fname: str):
    if fname:
        target = (DIST / fname).resolve()
        if str(target).startswith(str(DIST)) and target.is_file():
            return FileResponse(target)
    idx = DIST / "index.html"
    if idx.exists():
        return FileResponse(idx)
    raise HTTPException(status_code=404, detail="Not Found")
