"""Agent 状态定义"""
from typing import TypedDict, List, Optional, Annotated
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]
    intent: Optional[str]
    tool_results: List[dict]
    retry_count: int
    needs_human: bool
    is_complete: bool
    user_id: Optional[str]
    conversation_id: Optional[str]