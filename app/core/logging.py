"""结构化日志"""
import logging, uuid
from contextvars import ContextVar
import structlog

request_id_var: ContextVar[str] = ContextVar("request_id", default="")

def add_request_id(logger, method_name, event_dict):
    event_dict["request_id"] = request_id_var.get("")
    return event_dict

def setup_logging(debug=False):
    structlog.configure(
        processors=[structlog.contextvars.merge_contextvars, add_request_id,
                    structlog.processors.add_log_level, structlog.processors.TimeStamper(fmt="iso"),
                    structlog.processors.format_exc_info,
                    structlog.dev.ConsoleRenderer() if debug else structlog.processors.JSONRenderer()],
        wrapper_class=structlog.make_filtering_bound_logger(logging.DEBUG if debug else logging.INFO),
        logger_factory=structlog.PrintLoggerFactory(), cache_logger_on_first_use=True)

def get_logger(name=None): return structlog.get_logger(name)
def generate_request_id(): return f"req_{uuid.uuid4().hex[:16]}"