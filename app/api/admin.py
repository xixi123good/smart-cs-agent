"""管理看板 API（仅管理员）"""
from fastapi import APIRouter, Depends
from app.core.security import require_role
from app.models.user import User, UserRole
from app.observability.metrics import metrics
from app.core.exceptions import success_response

router = APIRouter(prefix="/api/admin", tags=["管理"])


@router.get("/metrics")
async def get_metrics(current_user: User = Depends(require_role(UserRole.ADMIN))):
    """获取运营指标（仅管理员）"""
    return success_response(metrics.get_summary())