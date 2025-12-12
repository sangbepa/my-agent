# src/tools/visualization.py
from __future__ import annotations
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from pathlib import Path
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from src.core.state import AnalysisSession

# 일본어 폰트 지원
try:
    import japanize_matplotlib
except ImportError:
    pass # 폰트가 없으면 깨질 수 있음

OUTPUT_DIR = Path("output")

def register(mcp: FastMCP, session: AnalysisSession) -> None:
    @mcp.tool()
    def plot_keyword_freq(data: dict | None = None, title: str = "Keyword Frequency") -> str:
        """
        키워드 빈도수 딕셔너리(extract_keywords 결과)를 받아 막대 그래프를 그립니다.
        data 인자가 없으면 session.last_result를 사용합니다.
        """
        if data is None:
            data = session.last_result
            
        if not isinstance(data, dict):
            raise ToolError("시각화할 데이터가 딕셔너리 형태가 아닙니다.")

        try:
            df = pd.DataFrame(list(data.items()), columns=['Keyword', 'Count'])
            
            plt.figure(figsize=(10, 6))
            sns.barplot(data=df, x='Count', y='Keyword')
            plt.title(title)
            
            OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
            filepath = OUTPUT_DIR / "keyword_freq.png"
            plt.savefig(filepath, bbox_inches='tight')
            plt.close()
            
            return f"키워드 분석 그래프가 '{filepath}'에 저장되었습니다."
        except Exception as e:
            raise ToolError(f"그래프 생성 중 오류: {str(e)}")