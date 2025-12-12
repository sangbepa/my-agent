# src/tools/infra.py
from __future__ import annotations

import os
from typing import List, Dict, Any

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

from src.core.state import AnalysisSession, PipelineConfig


def _get_db_url() -> str | None:
    return os.getenv("DATABASE_URL")


def register(mcp: FastMCP, session: AnalysisSession) -> None:
    @mcp.tool()
    def define_pipeline(name: str, steps: List[Dict[str, Any]]) -> str:
        """
        분석 파이프라인을 정의합니다.
        (지금은 단순히 세션에 저장만 하고, 나중에 실제 실행 로직을 붙일 수 있습니다.)

        steps 예시:
        [
          {"tool": "load_csv", "args": {"name": "sales", "filename": "sales.csv"}},
          {"tool": "describe_numeric", "args": {"name": "sales"}}
        ]
        """
        try:
            if not name.strip():
                raise ToolError("파이프라인 이름이 비어있습니다.")
            
            if not isinstance(steps, list):
                raise ToolError(f"steps는 리스트여야 합니다. 받은 타입: {type(steps)}")

            config = PipelineConfig(name=name, steps=steps)
            session.set_pipeline(config)
            return f"파이프라인 '{name}' 이(가) {len(steps)}개 스텝으로 정의되었습니다."
        except ToolError:
            raise
        except Exception as e:
            raise ToolError(f"파이프라인 정의 중 오류 발생: {name} - {str(e)}")

    @mcp.tool()
    def list_pipelines() -> list[str]:
        """
        정의된 파이프라인 이름 목록을 반환합니다.
        """
        return session.list_pipelines()

    @mcp.tool()
    def generate_table_ddl(df_name: str, table_name: str) -> str:
        """
        DataFrame 컬럼 정보를 기반으로 Postgres용 CREATE TABLE DDL을 생성합니다.
        (실제 실행은 하지 않고, 나중에 자동 인프라 구성의 베이스로 사용 가능)
        """
        import pandas as pd

        df = session.get_df(df_name)
        if df is None:
            raise ToolError(f"세션에 '{df_name}' 데이터셋이 없습니다.")

        try:
            # 아주 단순한 타입 매핑 (필요 시 확장)
            def map_dtype(dtype: pd.api.types.CategoricalDtype | Any) -> str:
                if "int" in str(dtype):
                    return "BIGINT"
                if "float" in str(dtype):
                    return "DOUBLE PRECISION"
                if "datetime" in str(dtype):
                    return "TIMESTAMP"
                if "bool" in str(dtype):
                    return "BOOLEAN"
                return "TEXT"

            columns_ddl = []
            for col, dtype in df.dtypes.items():
                col_type = map_dtype(dtype)
                columns_ddl.append(f'    "{col}" {col_type}')

            if not columns_ddl:
                raise ToolError(f"데이터셋 '{df_name}'에 컬럼이 없습니다.")

            ddl = f'CREATE TABLE IF NOT EXISTS "{table_name}" (\n' + ",\n".join(columns_ddl) + "\n);"
            session.last_result = ddl
            return ddl
        except Exception as e:
            raise ToolError(f"DDL 생성 중 오류 발생: {df_name} - {str(e)}")

    @mcp.tool()
    def apply_table_schema(df_name: str, table_name: str) -> str:
        """
        생성된 DDL을 실제 DB에 적용합니다.
        DATABASE_URL 환경변수가 설정되어 있어야 합니다.
        """
        db_url = _get_db_url()
        if not db_url:
            raise ToolError("DATABASE_URL 환경변수가 설정되어 있지 않습니다.")

        try:
            ddl = generate_table_ddl(df_name, table_name)
        except ToolError:
            raise
        except Exception as e:
            raise ToolError(f"DDL 생성 중 오류 발생: {str(e)}")

        try:
            engine = create_engine(db_url)
            with engine.begin() as conn:
                from sqlalchemy import text
                conn.execute(text(ddl))  # type: ignore[arg-type]

            return f"DB에 테이블 스키마를 적용했습니다: {table_name}"
        except SQLAlchemyError as e:
            raise ToolError(f"DB 스키마 적용 중 SQL 오류 발생: {table_name} - {str(e)}")
        except Exception as e:
            raise ToolError(f"DB 스키마 적용 중 오류 발생: {table_name} - {str(e)}")
