"""评分、分级、优先级与潜力星级计算逻辑。

评分模型（7 维，满分 100）：
- research_originality: 20
- academic_impact: 20
- code_engineering_impact: 20
- open_source_community_impact: 10
- future_potential: 15
- hiring_fit: 10
- evidence_quality: 5
"""
from models import Candidate, CandidateOut, Scores


def compute(c: Candidate) -> CandidateOut:
    s = c.scores
    total = round(
        s.research_originality
        + s.academic_impact
        + s.code_engineering_impact
        + s.open_source_community_impact
        + s.future_potential
        + s.hiring_fit
        + s.evidence_quality,
        1,
    )

    # 推荐等级：高分但证据不足不得评 A+
    if total >= 85 and s.evidence_quality >= 4.5:
        level = "A+"
    elif total >= 76:
        level = "A"
    elif total >= 55:
        level = "B"
    else:
        level = "C"

    # 招聘优先级
    priority = {
        "A+": "P0",
        "A": "P1",
        "B": "P2",
        "C": "P3",
    }[level]

    # 潜力星级（基于 future_potential，满分 15）
    fp = s.future_potential
    if fp >= 13.5:
        stars = "★★★★★"
    elif fp >= 11:
        stars = "★★★★"
    elif fp >= 8:
        stars = "★★★"
    elif fp >= 5:
        stars = "★★"
    else:
        stars = "★"

    out = CandidateOut(
        **c.model_dump(),
        total=total,
        level=level,
        priority=priority,
        potential_stars=stars,
    )
    return out
