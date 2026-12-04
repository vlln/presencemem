"""LongMemEval benchmark 接入管线（2026-12-02）。

模块：
- longmemeval: 数据加载、session→MemoryItem 转换、分层抽样
- eval_loop: 单题 QA agent 循环（memory_search/fetch 工具）
- judge: LLM 评判答案对错（含 abstention 处理）
"""
