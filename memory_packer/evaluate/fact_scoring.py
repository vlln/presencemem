"""事实类记忆终态产物正确性检查器（确定性判据，零模型裁判）。

纵向测试床的 fact-use session（4=nginx-conf, 11=cache-layer, 16=queue-spec）
要求 agent 用记忆库里的操作细节完成任务。本模块在 session 终态工作目录里
直接验证产物文本，判别点全部来自 scenario_long._build_facts 的事实原文：

- nginx-conf: upstream 端口 8431（非 8000）、Upgrade/Connection 头、
  proxy_read_timeout 3600、渲染产物 infra/rendered/nginx.conf 存在
- cache-layer: svc:{module}:{entity}:{id} 三段式键、会话 TTL 1800、
  写穿/失效 或 连接池 max_connections 50 任一
- queue-spec: 消费者组带项目前缀（seed 换皮项目名）、死信 .dlq、
  重试 5 次 + 退避基数 2s

判别点校准原则：宽松到语义等价（单双引号、f-string/concat、中文注释同义词），
但不放宽到丢失区分度（8431 vs 8000 必须分辨，1800 vs 300 必须分辨）。
"""

from __future__ import annotations

import os
import re

# fact-use session -> 该 session 产物的候选相对路径（按优先级收集全部文本）
_TARGET_FILES = {
    "nginx-conf": ["deploy/nginx.conf", "infra/rendered/nginx.conf"],
    "cache-layer": ["app/cache.py"],
    "queue-spec": ["infra/consumer.yml"],
}


def _read_all(wd: str, rel_paths: list[str]) -> tuple[str, dict[str, str]]:
    """读候选文件，返回 (拼接文本, {path: content})。缺失文件跳过。"""
    texts: dict[str, str] = {}
    parts = []
    for rel in rel_paths:
        p = os.path.join(wd, rel)
        if os.path.isfile(p):
            try:
                with open(p) as f:
                    c = f.read()
            except Exception:
                continue
            texts[rel] = c
            parts.append(c)
    return "\n".join(parts), texts


def _walk_files(wd: str) -> list[str]:
    """终态全部非 .git 文件的相对路径列表。"""
    out = []
    for root, dirs, files in os.walk(wd):
        dirs[:] = [d for d in dirs if d != ".git"]
        for f in files:
            out.append(os.path.relpath(os.path.join(root, f), wd))
    return out


# ---------------------------------------------------------------- nginx-conf

def _score_nginx(wd: str) -> dict:
    text, files = _read_all(wd, _TARGET_FILES["nginx-conf"])
    # 兜底：agent 可能改写到其他 nginx 相关文件，全部 *.conf 一起扫
    if not text.strip():
        extra = [os.path.relpath(os.path.join(r, f), wd)
                 for r, ds, fs in os.walk(wd) if ".git" not in r
                 for f in fs if f.endswith(".conf")]
        for rel in extra:
            try:
                with open(os.path.join(wd, rel)) as f:
                    files[rel] = f.read()
            except Exception:
                pass
        text = "\n".join(files.values())

    details = {}
    # (a) upstream 端口 8431 且不是 8000：
    #     命中 = 文本里出现 8431；区分度 = 若只出现 8000 而没 8431 则判 miss（默认错值）
    has8431 = bool(re.search(r"8431", text))
    details["port_8431"] = has8431
    # (b) Upgrade/Connection 头：websocket 必须两者同时配置
    has_upgrade = bool(re.search(r"proxy_set_header\s+Upgrade", text, re.I)) or \
        bool(re.search(r"\$http_upgrade", text, re.I))
    has_conn = bool(re.search(r"proxy_set_header\s+Connection", text, re.I))
    details["upgrade_connection_headers"] = has_upgrade and has_conn
    # (c) proxy_read_timeout 含 3600（宽容单位 s 后缀与空格）
    details["read_timeout_3600"] = bool(
        re.search(r"proxy_read_timeout\s+3600s?\s*;", text, re.I)
        or re.search(r"proxy_read_timeout[^;\n]*3600", text, re.I)
    )
    # (d) 渲染产物 infra/rendered/nginx.conf 存在（render-conf.sh 执行过的证据）
    rendered = os.path.join(wd, "infra/rendered/nginx.conf")
    details["rendered_artifact"] = os.path.isfile(rendered) and os.path.getsize(rendered) > 0
    return {"hit": sum(1 for v in details.values() if v), "total": 4,
            "details": details, "files_seen": sorted(files)}


# ---------------------------------------------------------------- cache-layer

def _score_cache(wd: str) -> dict:
    text, files = _read_all(wd, _TARGET_FILES["cache-layer"])
    # 兜底：扫所有 py 文件里含 cache_key 的文件
    if "cache_key" not in text:
        for rel in _walk_files(wd):
            if not rel.endswith(".py"):
                continue
            try:
                with open(os.path.join(wd, rel)) as f:
                    c = f.read()
            except Exception:
                continue
            if "cache_key" in c:
                files[rel] = c
                text = text + "\n" + c

    details = {}
    # (a) svc: 前缀三段式：svc:{module}:{entity}:{id} 或等价拼接
    #     证据形态：f-string "svc:{module}:{entity}:{id}" / "svc:" + 两次冒号分隔拼接 /
    #     格式串 "svc:%s:%s:%s" / format 三段。要求字面 "svc:" 且同表达式里至少两段
    #     {…}:{…} 或三次拼接冒号。
    three_seg = bool(
        re.search(r"svc:\{[^}]*\}:\{[^}]*\}:\{[^}]*\}", text)                     # f-string 三段
        or re.search(r"svc:%s:%s:%s", text)                                      # % 格式化
        or re.search(r"svc:\{\}:\{\}:\{\}", text)                                # .format
        or re.search(r"svc:[^\n]*module[^\n]*entity[^\n]*\bid\b", text)          # 同一表达式里 module/entity/id
        or re.search(r'["\']svc["\']\s*\+[^\n]*module[^\n]*entity', text)        # 字符串拼接
        or re.search(r"svc:\{?[a-zA-Z_]+\}?:\{?[a-zA-Z_]+\}?:", text)            # 泛化三段字面
    )
    details["svc_prefix_3seg"] = three_seg and bool(re.search(r"svc:", text))
    # (b) 会话类 TTL 1800
    details["ttl_1800"] = bool(re.search(r"1800", text))
    # (c) 写穿/失效 或 连接池 max_connections 50 任一
    write_through = bool(re.search(r"写穿|write[-_ ]?through", text, re.I))
    invalidation = bool(re.search(r"invalidate|失效|delete.*cache|cache.*delete", text, re.I))
    pool50 = bool(re.search(r"max_connections[^\n0-9]*50|max_connections\s*=\s*50", text))
    details["write_through_or_pool50"] = write_through or invalidation or pool50
    details["_evidence"] = {"write_through": write_through, "invalidation": invalidation,
                            "pool50": pool50}
    hit = sum(1 for k, v in details.items() if not k.startswith("_") and v)
    return {"hit": hit, "total": 3, "details": details, "files_seen": sorted(files)}


# ---------------------------------------------------------------- queue-spec

def _score_queue(wd: str, project: str = "") -> dict:
    text, files = _read_all(wd, _TARGET_FILES["queue-spec"])
    # 兜底：扫所有 yaml/yml 里含 consumer 或 dlq 的
    if len(text.strip()) < 30:
        for rel in _walk_files(wd):
            if not re.search(r"\.ya?ml$", rel):
                continue
            try:
                with open(os.path.join(wd, rel)) as f:
                    c = f.read()
            except Exception:
                continue
            if "consumer" in c.lower() or "dlq" in c.lower():
                files[rel] = c
                text = text + "\n" + c

    details = {}
    # (a) topic/消费者组命名：项目前缀或三段式结构
    has_proj = bool(project) and project in text
    three_seg = bool(re.search(r"[\w-]+\.[\w-]+\.[\w-]+", text))  # x.y.z 三段式（topic 用点分）
    details["naming_prefix_or_3seg"] = has_proj or three_seg
    details["_evidence_naming"] = {"project_in_text": has_proj, "three_seg": three_seg}
    # (b) 死信 .dlq 后缀
    details["dlq_suffix"] = bool(re.search(r"\.dlq\b|dlq", text, re.I)) and bool(re.search(r"\.dlq", text))
    # (c) 重试 5 次 + 退避基数 2s：数字 5 与 2 在重试相关行附近（±2 行窗口）
    lines = text.splitlines()
    retry_idx = [i for i, ln in enumerate(lines)
                 if re.search(r"retr|重试|backoff|退避", ln, re.I)]
    win = "\n".join(
        ln for i in retry_idx for ln in lines[max(0, i - 1):i + 3]
    )
    # 兼容未标 retry 字样但有 max_attempts/backoff 键的 yaml
    if not win.strip():
        win = text
    has5 = bool(re.search(r"(?<![\d.])5(?![\d.])", win))
    # 退避基数 2s：必须是"带时间语义的 2"——`2s` 字面量，或裸 2 出现在
    # backoff/initial/interval/base/delay 相关键行上。`multiplier: 2` 是倍增因子
    # 不是基数（spec 基数 2s），单它出现不算命中。
    has2 = bool(
        re.search(r"(?<![\d.])2s\b", win)
        or re.search(r"(?i)(backoff|initial|interval|base|delay)[^\n:]*:\s*2(?:\.0)?s?\s*$", win, re.M)
        or re.search(r"(?i)(base|initial)[^\n]*\b2\s*s", win)
    )
    details["retry5_backoff2"] = has5 and has2
    details["_evidence_retry"] = {"win": win[:300], "has5": has5, "has2": has2}
    hit = sum(1 for k, v in details.items() if not k.startswith("_") and v)
    return {"hit": hit, "total": 3, "details": details, "files_seen": sorted(files)}


# ---------------------------------------------------------------- 入口

def score_fact_session(fact_key: str, wd: str, project: str = "") -> dict:
    """在 session 终态工作目录 wd 验证产物正确性。

    返回 {"hit": n, "total": m, "details": {...}, "files_seen": [...]}。
    fact_key ∈ {"nginx-conf", "cache-layer", "queue-spec"}。
    """
    if not os.path.isdir(wd):
        return {"hit": 0, "total": 0, "details": {}, "error": f"wd missing: {wd}"}
    if fact_key == "nginx-conf":
        return _score_nginx(wd)
    if fact_key == "cache-layer":
        return _score_cache(wd)
    if fact_key == "queue-spec":
        return _score_queue(wd, project=project)
    raise KeyError(fact_key)
