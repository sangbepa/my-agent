# src/tools/common.py
from __future__ import annotations

from pathlib import Path
from typing import Optional

import pandas as pd
from fastmcp import FastMCP, Context
from fastmcp.exceptions import ToolError

from src.core.state import AnalysisSession, DatasetMeta
from src.utils.formatter import df_info_markdown


DATA_DIR = Path("data")
OUTPUT_DIR = Path("output")


def register(mcp: FastMCP, session: AnalysisSession) -> None:
    @mcp.tool()
    def list_datasets() -> list[str]:
        """
        현재 세션에 로드된 데이터셋 이름 목록을 반환합니다.
        """
        return session.list_dfs()

    @mcp.tool()
    def load_csv(name: str, filename: str, encoding: str = "utf-8", context: Context | None = None) -> str:
        """
        data/ 폴더의 CSV를 읽어서 세션에 등록합니다.

        - name: 세션에서 사용할 데이터셋 이름
        - filename: data/ 아래의 파일명 (예: 'sales.csv')
        """
        path = DATA_DIR / filename
        if not path.exists():
            raise ToolError(f"파일을 찾을 수 없습니다: {path}")

        try:
            df = pd.read_csv(path, encoding=encoding)
            meta = DatasetMeta(name=name, source="csv", description=str(path))
            session.set_df(name, df, meta)
            session.last_result = df

            return f"'{filename}' 로드 완료. 세션 이름: '{name}', shape={df.shape}"
        except pd.errors.EmptyDataError:
            raise ToolError(f"CSV 파일이 비어있습니다: {path}")
        except pd.errors.ParserError as e:
            raise ToolError(f"CSV 파일 파싱 오류: {path} - {str(e)}")
        except Exception as e:
            raise ToolError(f"CSV 파일 로드 중 오류 발생: {path} - {str(e)}")

    @mcp.tool()
    def load_excel(name: str, filename: str, sheet_name: Optional[str] = None, context: Context | None = None) -> str:
        """
        data/ 폴더의 엑셀 파일을 읽어서 세션에 등록합니다.
        """
        path = DATA_DIR / filename
        if not path.exists():
            raise ToolError(f"파일을 찾을 수 없습니다: {path}")

        try:
            df = pd.read_excel(path, sheet_name=sheet_name)
            meta = DatasetMeta(name=name, source="excel", description=str(path))
            session.set_df(name, df, meta)
            session.last_result = df

            return f"'{filename}' 로드 완료 (sheet={sheet_name}). 세션 이름: '{name}', shape={df.shape}"
        except ValueError as e:
            if "Worksheet named" in str(e) or "Worksheet" in str(e):
                raise ToolError(f"시트를 찾을 수 없습니다: {sheet_name} (파일: {path})")
            raise ToolError(f"Excel 파일 읽기 오류: {path} - {str(e)}")
        except Exception as e:
            raise ToolError(f"Excel 파일 로드 중 오류 발생: {path} - {str(e)}")

    @mcp.tool()
    def dataset_info(name: str, head_rows: int = 5, context: Context | None = None) -> str:
        """
        특정 데이터셋의 기본 정보를 Markdown으로 반환합니다.
        """
        df = session.get_df(name)
        if df is None:
            raise ToolError(f"세션에 '{name}' 데이터셋이 없습니다.")

        try:
            meta = session.get_meta(name)
            markdown = df_info_markdown(df, name=name, meta=meta, head_rows=head_rows)
            session.last_result = markdown

            return markdown
        except Exception as e:
            raise ToolError(f"데이터셋 정보 조회 중 오류 발생: {name} - {str(e)}")

    @mcp.tool()
    def save_dataset(name: str, filename: str, index: bool = False, context: Context | None = None) -> str:
        """
        세션의 DataFrame을 output/ 폴더에 CSV로 저장합니다.
        """
        df = session.get_df(name)
        if df is None:
            raise ToolError(f"세션에 '{name}' 데이터셋이 없습니다.")

        try:
            OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
            path = OUTPUT_DIR / filename
            df.to_csv(path, index=index, encoding="utf-8-sig")

            return f"'{name}' 데이터를 '{path}' 에 저장했습니다."
        except PermissionError:
            raise ToolError(f"파일 저장 권한이 없습니다: {path}")
        except OSError as e:
            raise ToolError(f"파일 저장 중 시스템 오류 발생: {path} - {str(e)}")
        except Exception as e:
            raise ToolError(f"데이터셋 저장 중 오류 발생: {name} - {str(e)}")
