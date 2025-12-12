# src/tools/statistics.py
from __future__ import annotations

from typing import List

import pandas as pd
from fastmcp import FastMCP, Context
from fastmcp.exceptions import ToolError

from src.core.state import AnalysisSession


def register(mcp: FastMCP, session: AnalysisSession) -> None:
    @mcp.tool()
    def describe_numeric(name: str, context: Context | None = None) -> dict:
        """
        수치형 컬럼에 대해 pandas.describe() 결과를 dict로 반환합니다.
        """
        df = session.get_df(name)
        if df is None:
            raise ToolError(f"세션에 '{name}' 데이터셋이 없습니다.")

        try:
            numeric_df = df.select_dtypes(include=["number"])
            if numeric_df.empty:
                raise ToolError(f"데이터셋 '{name}'에 수치형 컬럼이 없습니다.")

            desc = df.describe(include="number").to_dict()
            session.last_result = desc

            return desc
        except Exception as e:
            raise ToolError(f"통계 계산 중 오류 발생: {name} - {str(e)}")

    @mcp.tool()
    def correlation_matrix(name: str, cols: List[str] | None = None, context: Context | None = None) -> dict:
        """
        지정한 컬럼(또는 전체 수치형 컬럼)의 상관계수 행렬을 dict로 반환합니다.
        """
        df = session.get_df(name)
        if df is None:
            raise ToolError(f"세션에 '{name}' 데이터셋이 없습니다.")

        try:
            if cols:
                # 지정된 컬럼이 존재하는지 확인
                missing_cols = [col for col in cols if col not in df.columns]
                if missing_cols:
                    raise ToolError(f"컬럼을 찾을 수 없습니다: {missing_cols}")
                df = df[cols]

            numeric_df = df.select_dtypes(include=["number"])
            if numeric_df.empty:
                raise ToolError(f"데이터셋 '{name}'에 수치형 컬럼이 없습니다.")

            corr = df.corr(numeric_only=True)
            result = corr.to_dict()
            session.last_result = result

            return result
        except ToolError:
            raise
        except Exception as e:
            raise ToolError(f"상관계수 계산 중 오류 발생: {name} - {str(e)}")
