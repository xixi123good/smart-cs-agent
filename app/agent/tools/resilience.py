"""指数退避重试 + 熔断器"""
import asyncio
import time
from typing import Callable, Any
from app.core.logging import get_logger

logger = get_logger("agent.resilience")

# 不可重试的异常（参数错误、权限不足等，重试也没用）
NON_RETRYABLE = (ValueError, PermissionError, KeyError)


class CircuitBreaker:
    """熔断器：连续失败N次后，暂停服务一段时间"""

    def __init__(self, failure_threshold: int = 5, recovery_timeout: int = 60):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.failure_count = 0
        self.last_failure_time = 0
        self.state = "closed"  # closed=正常, open=熔断, half_open=试探

    def can_execute(self) -> bool:
        if self.state == "closed":
            return True
        if self.state == "open":
            if time.time() - self.last_failure_time > self.recovery_timeout:
                self.state = "half_open"
                logger.info("circuit_half_open")
                return True
            return False
        return True  # half_open 允许一次试探

    def record_success(self):
        self.failure_count = 0
        self.state = "closed"

    def record_failure(self):
        self.failure_count += 1
        self.last_failure_time = time.time()
        if self.failure_count >= self.failure_threshold:
            self.state = "open"
            logger.warning("circuit_open", failures=self.failure_count)


# 全局熔断器（每个工具一个）
_breakers: dict[str, CircuitBreaker] = {}


def get_breaker(tool_name: str) -> CircuitBreaker:
    if tool_name not in _breakers:
        _breakers[tool_name] = CircuitBreaker()
    return _breakers[tool_name]


async def call_with_retry(
    func: Callable,
    tool_name: str = "unknown",
    max_retries: int = 3,
    base_delay: float = 1.0,
    **kwargs,
) -> Any:
    """带重试和熔断的工具调用"""
    breaker = get_breaker(tool_name)

    if not breaker.can_execute():
        return {"success": False, "error": f"工具 {tool_name} 暂时不可用（熔断中），请稍后再试"}

    last_error = None
    for attempt in range(max_retries):
        try:
            result = await func(**kwargs)
            breaker.record_success()
            return {"success": True, "data": result}
        except NON_RETRYABLE as e:
            # 不可重试的错误，直接返回
            breaker.record_failure()
            return {"success": False, "error": str(e)}
        except Exception as e:
            last_error = e
            breaker.record_failure()
            if attempt < max_retries - 1:
                delay = base_delay * (2 ** attempt)  # 1s → 2s → 4s
                logger.warning("retry", tool=tool_name, attempt=attempt + 1, delay=delay)
                await asyncio.sleep(delay)

    return {"success": False, "error": f"重试{max_retries}次仍失败: {last_error}"}