# src/tools/crawler.py
from __future__ import annotations
import pandas as pd
import requests
from bs4 import BeautifulSoup
from fastmcp import FastMCP, Context
from fastmcp.exceptions import ToolError
from src.core.state import AnalysisSession, DatasetMeta

def register(mcp: FastMCP, session: AnalysisSession) -> None:
    @mcp.tool()
    def search_indeed_japan(keyword: str = "経理 DX", limit: int = 10) -> str:
        """
        Indeed Japan에서 키워드로 채용 공고를 검색하여 세션에 로드합니다.
        (실제 크롤링 시에는 User-Agent 설정 및 HTML 구조 분석이 필요합니다.)
        """
        # 가상의 데이터 (실제로는 requests로 html을 받아 파싱해야 함)
        # 예: 일본 회계 DX 관련 가상 데이터
        data = [
            {"company": "A Corp", "title": "経理DX推進リーダー", "salary": "800-1000万円", "desc": "SAP導入, Python, RPA活用"},
            {"company": "B Tech", "title": "会計システム導入コンサル", "salary": "600-900万円", "desc": "freee, MoneyForward, 簿記2級"},
            {"company": "C Holdings", "title": "経理事務(DX担当)", "salary": "400-600万円", "desc": "Excel VBA, Power Automate"},
        ]
        
        # 실제 구현 팁:
        # url = f"https://jp.indeed.com/jobs?q={keyword}"
        # response = requests.get(url) ... BeautifulSoup 파싱
        
        df = pd.DataFrame(data)
        
        dataset_name = f"indeed_{keyword}_{limit}"
        meta = DatasetMeta(name=dataset_name, source="crawled_indeed", description=f"Keyword: {keyword}")
        session.set_df(dataset_name, df, meta)
        
        return f"'{keyword}' 검색 결과 {len(df)}건을 '{dataset_name}' 데이터셋으로 로드했습니다."