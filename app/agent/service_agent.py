"""Service Agent：业务操作"""
from app.agent.tools.registry import registry
from app.agent.tools.resilience import call_with_retry
from app.agent.tools.service_tools import *  # 触发工具注册
from app.agent.tools.knowledge_tool import *  # 触发工具注册
from app.core.logging import get_logger
from app.services.approval import create_approval

logger = get_logger("agent.service")

# 意图关键词 → 工具名映射
INTENT_TOOL_MAP = {
    "订单": "order_query",
    "查询": "order_query",
    "工单": "ticket_create",
    "投诉": "ticket_create",
    "申请退款": "refund_calculate",
    "我要退款": "refund_calculate",
    "退钱": "refund_calculate",
}


def pick_tool(message: str) -> str:
    for keyword, tool_name in INTENT_TOOL_MAP.items():
        if keyword in message:
            return tool_name
    return "order_query"  # 默认查订单


async def handle_service(message: str, user_id: str = "") -> str:
    tool_name = pick_tool(message)
    logger.info("service_dispatch", tool=tool_name)

    # 带重试和熔断的工具调用
    result = await call_with_retry(
        func=registry.get_tool(tool_name)["func"],
        tool_name=tool_name,
        order_id="",
        title=message[:50],
        description=message,
        query=message,
        user_id=user_id,
    )

    if result.get("success"):
        data = result["data"]
        # 格式化输出
        if tool_name == "order_query":
            orders = data.get("orders", [])
            if not orders:
                return data.get("message", "未找到相关订单")
            lines = [data.get("message", "")]
            for o in orders:
                lines.append(f"  {o['order_no']} | {o['product']} | ¥{o['amount']} | {o['status']} | {o['created_at']}")
            return "\n".join(lines)
        elif tool_name == "ticket_create":
            return f"工单已创建！\n工单号：{data['ticket_no']}\n状态：{data['status']}\n{data.get('message', '我们会尽快处理。')}"
        elif tool_name == "ticket_query":
            tickets = data.get("tickets", [])
            if not tickets:
                return data.get("message", "暂无工单记录")
            lines = [data.get("message", "")]
            for t in tickets:
                lines.append(f"  {t['ticket_no']} | {t['title']} | {t['priority']} | {t['status']}")
            return "\n".join(lines)
        elif tool_name == "refund_calculate":
            amount = data.get('refund_amount', 0)
            if amount > 100:
                # 大额退款需人工审批
                await create_approval(
                    action="refund",
                    amount=amount,
                    user_id=user_id or "customer",
                    reason=f"用户申请退款 ¥{amount}，政策：{data.get('policy', '')}",
                )
                return f"退款金额 ¥{amount} 超过100元，已提交人工审批，预计1个工作日内处理。\n{data.get('policy', '')}"
            return f"退款计算结果：\n可退金额：¥{amount}\n{data.get('policy', '')}"
    return f"操作失败：{result.get('error', '未知错误')}"