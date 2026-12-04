"loguru \u65e5\u5fd7\u914d\u7f6e \u2014\u2014 \u5199\u5165\u9879\u76ee\u6839 app.log\uff08\u5df2 gitignore\uff09\u3002"

from loguru import logger

from .config import PROJECT_ROOT

logger.remove()
logger.add(
    str(PROJECT_ROOT / "app.log"),
    rotation="5 MB",
    encoding="utf-8",
    level="DEBUG",
    format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <7} | {name}:{function}:{line} | {message}",
)

__all__ = ["logger"]
