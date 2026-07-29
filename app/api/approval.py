"""审批 API（仅管理员）"""
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from app.core.security import require_role
from app.models.user import User, UserRole
from app.services.approval import get_pending_approvals, resolve_approval
from app.core.exceptions import success_response, NotFoundException

router = APIRouter(prefix="/api/approval", tags=["审批"])


class ResolveRequest(BaseModel):
    approval_id: str
    approved: bool


@router.get("/pending")
async def list_pending(current_user: User = Depends(require_role(UserRole.ADMIN))):
    """查看待审批列表"""
    return success_response(get_pending_approvals())


@router.post("/resolve")
async def resolve(req: ResolveRequest, current_user: User = Depends(require_role(UserRole.ADMIN))):
    """审批通过/拒绝"""
    result = await resolve_approval(req.approval_id, req.approved, current_user.email)
    if not result:
        raise NotFoundException("审批工单不存在或已处理")
    return success_response(result)