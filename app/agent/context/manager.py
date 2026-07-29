"""五层上下文管理器"""
from typing import List, Dict
from app.core.logging import get_logger

logger = get_logger("context")

# 每层的Token预算
TOKEN_BUDGET = {
    "system": 500,       # 系统提示词
    "user_profile": 200, # 用户画像
    "history": 2000,     # 对话历史
    "tool_results": 800, # 工具调用结果
    "knowledge": 500,    # 知识库检索内容
}


def estimate_tokens(text: str) -> int:
    """估算token数（中文约1.5字/token）"""
    return int(len(text) / 1.5)


def truncate(text: str, budget: int) -> str:
    """超预算时截断"""
    max_chars = int(budget * 1.5)
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + "...(截断)"


class ContextManager:
    """管理五层上下文，确保总Token不超限"""

    def __init__(self):
        self.system_prompt = ""
        self.user_profile = ""
        self.history: List[Dict] = []
        self.tool_results: List[str] = []
        self.knowledge: List[str] = []

    def add_history(self, role: str, content: str):
        """添加对话记录，保留最近20条（滑动窗口）"""
        self.history.append({"role": role, "content": content})
        if len(self.history) > 20:
            self.history = self.history[-20:]

    def set_knowledge(self, chunks: List[str]):
        """设置检索到的知识"""
        self.knowledge = chunks

    def set_tool_results(self, results: List[str]):
        """设置工具调用结果"""
        self.tool_results = results

    def build(self) -> str:
        """组装最终上下文（按优先级截断）"""
        parts = [truncate(self.system_prompt, TOKEN_BUDGET["system"])]

        if self.user_profile:
            parts.append(f"[用户画像] {truncate(self.user_profile, TOKEN_BUDGET['user_profile'])}")

        # 对话历史只取最近10条
        hist = "\n".join(f"{h['role']}: {h['content']}" for h in self.history[-10:])
        parts.append(truncate(hist, TOKEN_BUDGET["history"]))

        if self.tool_results:
            parts.append(truncate("\n".join(self.tool_results), TOKEN_BUDGET["tool_results"]))

        if self.knowledge:
            parts.append(truncate("\n---\n".join(self.knowledge), TOKEN_BUDGET["knowledge"]))

        total = "\n\n".join(parts)
        logger.info("context_built", tokens=estimate_tokens(total), layers=5)
        return total