"""审批流服务"""
import uuid
from datetime import datetime
from typing import List, Dict
from app.core.logging import get_logger

logger = get_logger("services.approval")

# 内存存储（生产环境用数据库）
_pending_approvals: List[Dict] = []


async def create_approval(action: str, amount: float, user_id: str, reason: str) -> Dict:
    """创建审批工单"""
    approval = {
        "id": str(uuid.uuid4()),
        "action": action,
        "amount": amount,
        "user_id": user_id,
        "reason": reason,
        "status": "pending",
        "created_at": datetime.now().isoformat(),
        "resolved_at": None,
        "resolved_by": None,
    }
    _pending_approvals.append(approval)
    logger.info("approval_created", id=approval["id"], action=action, amount=amount)
    return approval


async def resolve_approval(approval_id: str, approved: bool, resolver: str) -> Dict:
    """处理审批（管理员操作）"""
    for item in _pending_approvals:
        if item["id"] == approval_id and item["status"] == "pending":
            item["status"] = "approved" if approved else "rejected"
            item["resolved_at"] = datetime.now().isoformat()
            item["resolved_by"] = resolver
            logger.info("approval_resolved", id=approval_id, status=item["status"])
            return item
    return None


def get_pending_approvals() -> List[Dict]:
    """获取所有待审批工单"""
    return [a for a in _pending_approvals if a["status"] == "pending"]