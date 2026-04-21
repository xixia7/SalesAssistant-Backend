"""
解析模型返回的纯文本，提取【客户状态判断】【建议策略】与三条话术。
容错：若格式略有偏差，尽量兜底，避免整请求失败。
"""

import re
from dataclasses import dataclass
from typing import List, Optional, Tuple


@dataclass
class ParsedContent:
    """解析后的中间结构。"""

    analysis: str
    strategy: str
    responses: List[Tuple[str, str]]  # (type_label, text)


def _extract_section(content: str, start_marker: str, end_marker: Optional[str]) -> str:
    """
    从 content 中截取 start_marker 之后到 end_marker（不含）之间的文本。
    end_marker 为 None 时取到文末。
    """
    idx = content.find(start_marker)
    if idx < 0:
        return ""
    body = content[idx + len(start_marker) :].lstrip("\n")
    if end_marker:
        end_idx = body.find(end_marker)
        if end_idx >= 0:
            body = body[:end_idx]
    return body.strip()


def parse_model_output(raw: str) -> ParsedContent:
    """
    按约定格式解析模型输出。
    期望包含：【客户状态判断】…【建议策略】…【推荐话术】…1.（温和型）…
    """
    text = raw.strip()

    # 分段提取
    analysis = _extract_section(text, "【客户状态判断】", "【建议策略】")
    strategy = _extract_section(text, "【建议策略】", "【推荐话术】")
    scripts_part = _extract_section(text, "【推荐话术】", None)

    # 若标题缺失，尝试整段作为话术区兜底
    if not scripts_part and "【推荐话术】" not in text:
        scripts_part = text

    # 用正则匹配 1.（温和型）内容 直到下一个 2. 或文末
    pattern = re.compile(
        r"(?:^|\n)\s*(\d+)\s*[\.、．]\s*（\s*(温和型|推进型|共鸣型)\s*）\s*\n([\s\S]*?)(?=(?:\n\s*\d+\s*[\.、．]\s*（|$))",
        re.MULTILINE,
    )
    matches = list(pattern.finditer(scripts_part))

    responses: List[Tuple[str, str]] = []
    for m in matches:
        label = m.group(2).strip()
        body = m.group(3).strip()
        if body:
            responses.append((label, body))

    # 若正则未命中，尝试宽松分割
    if len(responses) < 3:
        responses = _fallback_split_scripts(scripts_part)

    # 保证三条：不足则占位，避免前端崩溃
    default_order = ["温和型", "推进型", "共鸣型"]
    filled: List[Tuple[str, str]] = []
    for i, default_type in enumerate(default_order):
        if i < len(responses):
            filled.append((responses[i][0] or default_type, responses[i][1]))
        else:
            filled.append((default_type, "（生成内容不完整，请重试或缩短客户原话）"))
    responses = filled[:3]

    if not analysis:
        analysis = "（未能解析客户状态，请查看原始回复或重试）"
    if not strategy:
        strategy = "（未能解析建议策略，请查看原始回复或重试）"

    return ParsedContent(analysis=analysis, strategy=strategy, responses=responses)


def _fallback_split_scripts(scripts_part: str) -> List[Tuple[str, str]]:
    """宽松兜底：按行查找（温和型）等关键字分段。"""
    lines = scripts_part.splitlines()
    current_type: Optional[str] = None
    buf: list[str] = []
    out: list[tuple[str, str]] = []

    type_keywords = {"温和型", "推进型", "共鸣型"}

    def flush():
        nonlocal buf, current_type
        if current_type and buf:
            out.append((current_type, "\n".join(buf).strip()))
        buf = []

    for line in lines:
        stripped = line.strip()
        matched_type: Optional[str] = None
        for kw in type_keywords:
            if f"（{kw}）" in stripped or f"({kw})" in stripped:
                matched_type = kw
                break
        if matched_type:
            flush()
            current_type = matched_type
            # 同行可能还有正文
            tail = re.split(r"[（(]温和型[）)]|[（(]推进型[）)]|[（(]共鸣型[）)]", stripped)
            if len(tail) > 1 and tail[-1].strip():
                buf.append(tail[-1].strip())
            continue
        if current_type:
            buf.append(line)

    flush()
    return out
