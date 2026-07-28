"""工具注册中心"""
from typing import Callable, Dict, Any
from app.core.logging import get_logger

logger = get_logger("agent.tools")


class ToolRegistry:
    def __init__(self):
        self._tools: Dict[str, Dict[str, Any]] = {}

    def register(self, name: str, description: str, func: Callable):
        self._tools[name] = {
            "name": name,
            "description": description,
            "func": func,
        }
        logger.info("tool_registered", tool=name)

    def get_tool(self, name: str):
        return self._tools.get(name)

    def list_tools(self) -> list:
        return [{"name": t["name"], "description": t["description"]} for t in self._tools.values()]

    async def execute(self, name: str, **kwargs) -> dict:
        tool = self._tools.get(name)
        if not tool:
            return {"error": f"工具 {name} 不存在"}
        try:
            result = await tool["func"](**kwargs)
            return {"success": True, "data": result}
        except Exception as e:
            logger.error("tool_error", tool=name, error=str(e))
            return {"success": False, "error": str(e)}


registry = ToolRegistry()