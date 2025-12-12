# src/tools/__init__.py
from __future__ import annotations

from fastmcp import FastMCP

from src.core.state import AnalysisSession
from . import common, statistics, infra


def register_all_tools(mcp: FastMCP, session: AnalysisSession) -> None:
    """
    여기에 새 모듈을 추가해 나가면 됨.
    예: from . import stock; stock.register(mcp, session)
    """
    common.register(mcp, session)
    statistics.register(mcp, session)
    infra.register(mcp, session)
