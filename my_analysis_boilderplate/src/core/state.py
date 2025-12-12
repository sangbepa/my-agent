# src/core/state.py
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Optional, List

import pandas as pd


@dataclass
class DatasetMeta:
    name: str
    source: str  # "csv", "excel", "db", "generated" 등
    description: str | None = None


@dataclass
class PipelineConfig:
    name: str
    steps: List[Dict[str, Any]] = field(default_factory=list)


class AnalysisSession:
    """
    - 여러 개의 DataFrame을 이름으로 관리
    - 마지막 결과/메타정보
    - 간단한 파이프라인 정의(지금은 메모리 기반, 나중에 YAML/DB로 확장 가능)
    """

    def __init__(self) -> None:
        self._dfs: Dict[str, pd.DataFrame] = {}
        self._metas: Dict[str, DatasetMeta] = {}
        self._pipelines: Dict[str, PipelineConfig] = {}
        self._last_result: Any = None

    # ----------------------
    # DataFrame 관리
    # ----------------------
    def set_df(self, name: str, df: pd.DataFrame, meta: Optional[DatasetMeta] = None) -> None:
        self._dfs[name] = df
        if meta:
            self._metas[name] = meta

    def get_df(self, name: str) -> Optional[pd.DataFrame]:
        return self._dfs.get(name)

    def list_dfs(self) -> List[str]:
        return list(self._dfs.keys())

    def get_meta(self, name: str) -> Optional[DatasetMeta]:
        return self._metas.get(name)

    # ----------------------
    # 마지막 결과
    # ----------------------
    @property
    def last_result(self) -> Any:
        return self._last_result

    @last_result.setter
    def last_result(self, value: Any) -> None:
        self._last_result = value

    # ----------------------
    # 파이프라인 관리 (인프라용 확장 포인트)
    # ----------------------
    def set_pipeline(self, config: PipelineConfig) -> None:
        self._pipelines[config.name] = config

    def get_pipeline(self, name: str) -> Optional[PipelineConfig]:
        return self._pipelines.get(name)

    def list_pipelines(self) -> List[str]:
        return list(self._pipelines.keys())
