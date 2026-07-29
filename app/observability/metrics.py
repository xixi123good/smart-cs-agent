"""运营指标收集"""
import time
from collections import defaultdict
from app.core.logging import get_logger

logger = get_logger("observability.metrics")


class MetricsCollector:
    def __init__(self):
        self.total_requests = 0
        self.intent_counts = defaultdict(int)
        self.total_latency_ms = 0
        self.error_count = 0
        self.start_time = time.time()

    def record(self, intent: str, latency_ms: int, success: bool = True):
        self.total_requests += 1
        self.intent_counts[intent] += 1
        self.total_latency_ms += latency_ms
        if not success:
            self.error_count += 1

    def get_summary(self) -> dict:
        avg_latency = self.total_latency_ms / max(self.total_requests, 1)
        uptime = int(time.time() - self.start_time)
        return {
            "total_requests": self.total_requests,
            "intent_distribution": dict(self.intent_counts),
            "avg_latency_ms": round(avg_latency, 1),
            "error_count": self.error_count,
            "error_rate": f"{self.error_count / max(self.total_requests, 1) * 100:.1f}%",
            "uptime_seconds": uptime,
        }


# 全局单例
metrics = MetricsCollector()