"""业务操作工具 - 真实数据库版"""
import uuid
from datetime import datetime
from sqlalchemy import select, desc
from app.agent.tools.registry import registry
from app.core.database import AsyncSessionLocal
from app.models.order import Order
from app.models.ticket import Ticket


async def order_query(order_id: str = "", user_id: str = "", **kwargs) -> dict:
    """查询订单状态"""
    async with AsyncSessionLocal() as session:
        if order_id:
            stmt = select(Order).where(Order.order_no.ilike(f"%{order_id}%"))
        elif user_id:
            stmt = select(Order).where(Order.user_id == user_id).order_by(desc(Order.created_at))
        else:
            stmt = select(Order).order_by(desc(Order.created_at)).limit(5)

        result = await session.execute(stmt)
        orders = result.scalars().all()

        if not orders:
            return {"message": "未找到相关订单", "orders": []}

        status_map = {
            "pending": "待支付", "paid": "已支付", "shipped": "已发货",
            "completed": "已完成", "refunding": "退款中",
            "refunded": "已退款", "cancelled": "已取消",
        }
        order_list = []
        for o in orders[:5]:
            order_list.append({
                "order_no": o.order_no,
                "product": o.product_name,
                "amount": o.amount,
                "status": status_map.get(o.status, o.status),
                "payment": o.payment_method,
                "created_at": o.created_at.strftime("%Y-%m-%d"),
            })
        return {"message": f"找到 {len(order_list)} 条订单", "orders": order_list}


async def ticket_create(title: str = "", description: str = "", priority: str = "normal", user_id: str = "", **kwargs) -> dict:
    """创建工单"""
    ticket_no = f"TK-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:4].upper()}"
    async with AsyncSessionLocal() as session:
        # 确定有效的 user_id
        valid_user_id = None
        if user_id:
            try:
                valid_user_id = uuid.UUID(user_id)
            except (ValueError, AttributeError):
                pass
        if not valid_user_id:
            # 查询第一个客户用户作为fallback
            from app.models.user import User
            result = await session.execute(select(User).limit(1))
            first_user = result.scalars().first()
            if first_user:
                valid_user_id = first_user.id
            else:
                return {"message": "系统错误：无可用用户", "ticket_no": "", "status": "失败"}

        ticket = Ticket(
            id=uuid.uuid4(),
            ticket_no=ticket_no,
            user_id=valid_user_id,
            title=title or "用户咨询",
            description=description,
            priority=priority,
            status="open",
        )
        session.add(ticket)
        await session.commit()
    return {
        "ticket_no": ticket_no,
        "title": title,
        "priority": priority,
        "status": "待处理",
        "message": f"工单 {ticket_no} 已创建，客服将在24小时内处理",
    }


async def ticket_query(user_id: str = "", **kwargs) -> dict:
    """查询工单"""
    async with AsyncSessionLocal() as session:
        if user_id:
            stmt = select(Ticket).where(Ticket.user_id == user_id).order_by(desc(Ticket.created_at))
        else:
            stmt = select(Ticket).order_by(desc(Ticket.created_at)).limit(10)
        result = await session.execute(stmt)
        tickets = result.scalars().all()

        if not tickets:
            return {"message": "暂无工单记录", "tickets": []}

        status_map = {"open": "待处理", "in_progress": "处理中", "resolved": "已解决", "closed": "已关闭"}
        ticket_list = []
        for t in tickets[:5]:
            ticket_list.append({
                "ticket_no": t.ticket_no,
                "title": t.title,
                "priority": t.priority,
                "status": status_map.get(t.status, t.status),
                "created_at": t.created_at.strftime("%Y-%m-%d"),
            })
        return {"message": f"找到 {len(ticket_list)} 条工单", "tickets": ticket_list}


async def refund_calculate(order_id: str = "", user_id: str = "", **kwargs) -> dict:
    """计算退款金额"""
    async with AsyncSessionLocal() as session:
        if order_id:
            stmt = select(Order).where(Order.order_no.ilike(f"%{order_id}%"))
        elif user_id:
            stmt = select(Order).where(
                Order.user_id == user_id,
                Order.status.in_(["paid", "completed"]),
            ).order_by(desc(Order.created_at))
        else:
            return {"message": "请提供订单号", "refund_amount": 0}

        result = await session.execute(stmt)
        order = result.scalars().first()

        if not order:
            return {"message": "未找到可退款的订单", "refund_amount": 0}

        days = (datetime.utcnow() - order.created_at).days
        amount = order.amount

        if days <= 7:
            refund = amount
            policy = "7天无理由全额退款"
        elif days <= 30:
            used_fee = amount / 30 * days
            refund = round(amount - used_fee, 2)
            policy = f"已使用{days}天，扣除¥{round(used_fee, 2)}，退还剩余"
        else:
            refund = 0
            policy = "超过30天不支持退款"

        return {
            "order_no": order.order_no,
            "product": order.product_name,
            "original_amount": amount,
            "days_since_purchase": days,
            "refund_amount": refund,
            "policy": f"适用政策：{policy}",
        }


registry.register("order_query", "查询用户订单状态和详情", order_query)
registry.register("ticket_create", "为用户创建售后工单", ticket_create)
registry.register("ticket_query", "查询用户的工单记录", ticket_query)
registry.register("refund_calculate", "根据购买时间计算退款金额", refund_calculate)