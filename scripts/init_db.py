"""一键建表 + 灌入种子数据"""
import asyncio
import sys
import uuid
from datetime import datetime, timedelta

sys.path.insert(0, ".")

from app.core.database import async_engine, AsyncSessionLocal, Base
from app.models.user import User, UserRole
from app.models.order import Order
from app.models.ticket import Ticket
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


async def main():
    # 1. 建表
    print("=" * 50)
    print("  智云科技 - 数据库初始化")
    print("=" * 50)
    print("\n[1/3] 创建数据表...")
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("  ✓ 所有表已就绪")

    # 2. 种子数据
    print("\n[2/3] 写入种子数据...")
    async with AsyncSessionLocal() as session:
        # --- 用户 ---
        users_data = [
            ("admin@zhiyun.com", "管理员", UserRole.ADMIN, 0),
            ("agent01@zhiyun.com", "客服小李", UserRole.AGENT, 0),
            ("agent02@zhiyun.com", "客服小王", UserRole.AGENT, 0),
            ("zhangsan@test.com", "张三", UserRole.CUSTOMER, 2),
            ("lisi@test.com", "李四", UserRole.CUSTOMER, 1),
            ("wangwu@test.com", "王五", UserRole.CUSTOMER, 0),
            ("vip@test.com", "VIP赵总", UserRole.CUSTOMER, 3),
        ]
        user_ids = {}
        for email, name, role, vip in users_data:
            existing = await session.execute(
                User.__table__.select().where(User.email == email)
            )
            row = existing.first()
            if row:
                user_ids[email] = row.id
                print(f"  · 用户已存在: {email}")
                continue
            u = User(
                id=uuid.uuid4(),
                email=email,
                hashed_password=pwd_context.hash("test123456"),
                full_name=name,
                role=role,
                vip_level=vip,
            )
            session.add(u)
            user_ids[email] = u.id
            print(f"  ✓ 用户: {email} ({name}, {role.value}, VIP{vip})")

        await session.flush()

        # --- 订单 ---
        orders_data = [
            ("zhangsan@test.com", "智云专业版年费", 468.00, "completed", "微信支付", 90),
            ("zhangsan@test.com", "智云企业版月费", 99.00, "paid", "对公转账", 5),
            ("lisi@test.com", "智云专业版年费", 468.00, "refunding", "支付宝", 12),
            ("wangwu@test.com", "智云免费版升级专业版", 49.00, "completed", "微信支付", 60),
            ("vip@test.com", "智云旗舰版年费", 11880.00, "completed", "对公转账", 200),
            ("vip@test.com", "额外存储空间100GB", 600.00, "paid", "对公转账", 3),
            ("lisi@test.com", "智云专业版月费", 49.00, "cancelled", "微信支付", 35),
        ]
        for i, (email, product, amount, status, pay, days_ago) in enumerate(orders_data):
            order_no = f"ORD-2026{str(i+1).zfill(4)}"
            existing = await session.execute(
                Order.__table__.select().where(Order.order_no == order_no)
            )
            if existing.first():
                continue
            o = Order(
                id=uuid.uuid4(),
                order_no=order_no,
                user_id=user_ids[email],
                product_name=product,
                amount=amount,
                status=status,
                payment_method=pay,
                created_at=datetime.utcnow() - timedelta(days=days_ago),
            )
            session.add(o)
            print(f"  ✓ 订单: {order_no} | {product} | ¥{amount} | {status}")

        # --- 工单 ---
        tickets_data = [
            ("zhangsan@test.com", "数据导出失败", "导出Excel时提示超过10万行限制，但实际只有5万行", "high", "in_progress"),
            ("lisi@test.com", "退款申请", "购买12天，申请按比例退款", "normal", "open"),
            ("wangwu@test.com", "无法邀请成员", "邀请链接发送后对方收不到邮件", "normal", "resolved"),
            ("vip@test.com", "私有化部署咨询", "想了解旗舰版私有化部署的具体流程和硬件要求", "low", "open"),
            ("zhangsan@test.com", "自动化规则不触发", "设置了状态变更通知但一直没有收到", "high", "open"),
        ]
        for i, (email, title, desc, priority, status) in enumerate(tickets_data):
            ticket_no = f"TK-2026{str(i+1).zfill(4)}"
            existing = await session.execute(
                Ticket.__table__.select().where(Ticket.ticket_no == ticket_no)
            )
            if existing.first():
                continue
            t = Ticket(
                id=uuid.uuid4(),
                ticket_no=ticket_no,
                user_id=user_ids[email],
                title=title,
                description=desc,
                priority=priority,
                status=status,
                created_at=datetime.utcnow() - timedelta(days=i * 2 + 1),
                resolved_at=datetime.utcnow() if status == "resolved" else None,
            )
            session.add(t)
            print(f"  ✓ 工单: {ticket_no} | {title} | {priority} | {status}")

        # --- 会话记录 ---
        from app.models.conversation import Conversation as Conv, Message

        convos_data = [
            ("zhangsan@test.com", "产品咨询", [
                ("user", "怎么创建项目看板？"),
                ("assistant", "登录智云平台后，点击左侧导航栏【项目管理】→【新建看板】即可创建"),
                ("user", "帮我查一下订单"),
                ("assistant", "您的订单 ORD-20260001 状态为已完成，金额468.00元"),
            ]),
            ("lisi@test.com", "退款咨询", [
                ("user", "我要退款"),
                ("assistant", "您的订单购买12天，按政策可退还80%即374.40元"),
            ]),
            ("vip@test.com", "转人工服务", [
                ("user", "转人工客服"),
                ("assistant", "已为您转接专属客户经理，请稍候"),
            ]),
        ]

        for email, title, messages in convos_data:
            conv = Conv(
                id=uuid.uuid4(),
                user_id=user_ids[email],
                title=title,
                status="active",
            )
            session.add(conv)
            await session.flush()
            for role, content in messages:
                msg = Message(
                    id=uuid.uuid4(),
                    conversation_id=conv.id,
                    role=role,
                    content=content,
                )
                session.add(msg)
        print(f"  ✓ 会话记录: {len(convos_data)} 组对话")

        await session.commit()

    # 3. 统计
    print("\n[3/3] 数据统计:")
    async with AsyncSessionLocal() as session:
        from sqlalchemy import select, func
        from app.models.conversation import Conversation as Conv
        for model, name in [(User, "用户"), (Order, "订单"), (Ticket, "工单"), (Conv, "会话")]:
            result = await session.execute(select(func.count()).select_from(model))
            count = result.scalar()
            print(f"  {name}: {count} 条")

    print(f"\n{'=' * 50}")
    print("  数据库初始化完成！")
    print("  所有测试账号密码: test123456")
    print(f"{'=' * 50}")


if __name__ == "__main__":
    asyncio.run(main())