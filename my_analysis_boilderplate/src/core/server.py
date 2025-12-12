# src/core/server.py
from __future__ import annotations

from fastmcp import FastMCP
from fastmcp.server.middleware.logging import LoggingMiddleware
from fastmcp.server.middleware.timing import TimingMiddleware

from src.core.state import AnalysisSession
from src.tools import register_all_tools


def create_server() -> FastMCP:
    """
    MCP 서버 + 세션 생성 후, 모든 tools 등록.
    미들웨어를 추가하여 로깅, 성능 모니터링을 활성화합니다.
    """
    server = FastMCP("UniversalDataAnalyst")
    session = AnalysisSession()

    # 미들웨어 등록 (순서 중요: 로깅 -> 타이밍)
    server.add_middleware(LoggingMiddleware())
    server.add_middleware(TimingMiddleware())

    # 모든 툴 모듈을 여기서 한 번에 등록
    register_all_tools(server, session)

    return server
