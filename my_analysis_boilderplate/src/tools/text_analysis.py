# src/tools/text_analysis.py
from __future__ import annotations
from collections import Counter
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from src.core.state import AnalysisSession
import pandas as pd

# 일본어 형태소 분석기 (없으면 에러 처리)
try:
    from janome.tokenizer import Tokenizer
    HAS_JANOME = True
except ImportError:
    HAS_JANOME = False

def register(mcp: FastMCP, session: AnalysisSession) -> None:
    @mcp.tool()
    def extract_keywords(dataset_name: str, target_col: str, top_n: int = 10) -> dict:
        """
        지정된 컬럼의 텍스트에서 명사(키워드)를 추출하여 빈도수를 반환합니다.
        회계 툴(freee, SAP)이나 기술 스택 분석에 유용합니다.
        """
        if not HAS_JANOME:
            raise ToolError("janome 라이브러리가 설치되지 않았습니다. (pip install janome)")

        df = session.get_df(dataset_name)
        if df is None:
            raise ToolError(f"세션에 '{dataset_name}' 데이터셋이 없습니다.")
            
        if target_col not in df.columns:
            raise ToolError(f"컬럼 '{target_col}'을 찾을 수 없습니다.")

        text_list = df[target_col].dropna().astype(str).tolist()
        t = Tokenizer()
        
        words = []
        for text in text_list:
            for token in t.tokenize(text):
                # 명사만 추출 (일반 명사, 고유 명사 등)
                if token.part_of_speech.startswith('名詞'):
                    if len(token.surface) > 1: # 한 글자는 제외
                        words.append(token.surface)
        
        counts = Counter(words).most_common(top_n)
        result = dict(counts)
        session.last_result = result # 결과 저장
        
        return result