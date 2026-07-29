"""Token 预算控制器"""
from typing import List, Dict
from app.agent.context.manager import estimate_tokens
from app.core.logging import get_logger

logger = get_logger("context.budget")

MAX_TOTAL_TOKENS = 4000  # 总预算上限

# 截断优先级（数字越大越先被砍）
TRUNCATION_ORDER = ["tool_results", "knowledge", "history", "user_profile"]


def enforce_budget(layers: Dict[str, str], max_tokens: int = MAX_TOTAL_TOKENS) -> Dict[str, str]:
    """
    检查总Token是否超限，超限则按优先级截断。
    layers: {"system": "...", "user_profile": "...", "history": "...", ...}
    返回截断后的 layers
    """
    total = sum(estimate_tokens(v) for v in layers.values())

    if total <= max_tokens:
        return layers

    logger.warning("budget_exceeded", total_tokens=total, max=max_tokens)
    result = dict(layers)

    for key in TRUNCATION_ORDER:
        if total <= max_tokens:
            break
        if key not in result or not result[key]:
            continue

        current_tokens = estimate_tokens(result[key])
        # 砍掉一半
        new_text = result[key][:len(result[key]) // 2] + "...(已压缩)"
        result[key] = new_text
        new_tokens = estimate_tokens(new_text)
        total = total - current_tokens + new_tokens
        logger.info("layer_truncated", layer=key, saved=current_tokens - new_tokens)

    # 如果还超，直接清空最低优先级
    if total > max_tokens:
        for key in TRUNCATION_ORDER:
            if key in result:
                result[key] = ""
                total = sum(estimate_tokens(v) for v in result.values())
                if total <= max_tokens:
                    break

    logger.info("budget_enforced", final_tokens=total)
    return result