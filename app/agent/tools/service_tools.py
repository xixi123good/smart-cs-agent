"""业务操作工具"""
import uuid
from datetime import datetime
from app.agent.tools.registry import registry


async def order_query(order_id: str = "", user_id: str = "", **kwargs) -> dict:
    """查询订单状态"""
    # 模拟数据库查询
    return {
        "order_id": order_id or f"ORD-{uuid.uuid4().hex[:8].upper()}",
        "status": "已完成",
        "amount": 299.00,
        "created_at": "2026-07-20",
        "product": "智云专业版年费",
    }


async def ticket_create(title: str = "", description: str = "", priority: str = "normal", **kwargs) -> dict:
    """创建工单"""
    ticket_id = f"TK-{uuid.uuid4().hex[:6].upper()}"
    return {
        "ticket_id": ticket_id,
        "title": title,
        "priority": priority,
        "status": "待处理",
        "created_at": datetime.now().isoformat(),
    }


async def refund_calculate(order_id: str = "", days_since_purchase: int = 3, **kwargs) -> dict:
    """计算退款金额"""
    amount = 299.00
    if days_since_purchase <= 7:
        refund = amount
        policy = "7天无理由全额退款"
    elif days_since_purchase <= 30:
        refund = amount * 0.8
        policy = "30天内扣除20%手续费"
    else:
        refund = 0
        policy = "超过30天不支持退款"
    return {"order_id": order_id, "refund_amount": refund, "policy": policy}


registry.register("order_query", "查询用户订单状态和详情", order_query)
registry.register("ticket_create", "为用户创建售后工单", ticket_create)
registry.register("refund_calculate", "根据购买时间计算退款金额", refund_calculate)