# src/utils/formatter.py
from __future__ import annotations

from typing import Optional

import pandas as pd

from src.core.state import DatasetMeta


def df_info_markdown(
    df: pd.DataFrame,
    name: str,
    meta: Optional[DatasetMeta] = None,
    head_rows: int = 5,
) -> str:
    lines: list[str] = []
    lines.append(f"# Dataset: `{name}`")
    if meta:
        lines.append(f"- Source: `{meta.source}`")
        if meta.description:
            lines.append(f"- Desc : {meta.description}")
    lines.append("")
    lines.append(f"- Shape: {df.shape[0]} rows × {df.shape[1]} cols")
    lines.append("")
    lines.append("## Columns")
    lines.append("")
    for col, dtype in df.dtypes.items():
        lines.append(f"- `{col}`: `{dtype}`")
    lines.append("")
    lines.append(f"## Head ({head_rows} rows)")
    lines.append("")
    lines.append(df.head(head_rows).to_markdown(index=False))

    return "\n".join(lines)
