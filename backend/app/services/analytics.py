from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


def analyze_csv(path: Path) -> tuple[str, dict[str, Any], list[tuple[str, dict[str, Any]]]]:
    df = pd.read_csv(path)
    metadata: dict[str, Any] = {
        "rows": int(len(df)),
        "columns": list(map(str, df.columns)),
        "missing_values": {str(k): int(v) for k, v in df.isna().sum().items() if int(v) > 0},
    }

    numeric = df.select_dtypes(include=[np.number])
    summary_lines = [
        f"Dataset {path.name}: {len(df)} baris, {len(df.columns)} kolom.",
        f"Kolom: {', '.join(map(str, df.columns))}.",
    ]
    if not numeric.empty:
        desc = numeric.describe().round(3).to_dict()
        metadata["numeric_summary"] = desc
        summary_lines.append("Statistik numerik: " + json.dumps(desc, ensure_ascii=False))

    # Lightweight anomaly hints suitable for a portfolio demo.
    anomalies: dict[str, int] = {}
    for column in numeric.columns:
        series = numeric[column].dropna()
        if len(series) < 5 or float(series.std(ddof=0)) == 0:
            continue
        z = ((series - series.mean()) / series.std(ddof=0)).abs()
        anomalies[str(column)] = int((z > 3).sum())
    metadata["zscore_anomaly_counts"] = anomalies
    if any(anomalies.values()):
        summary_lines.append("Jumlah kandidat anomali z-score > 3: " + json.dumps(anomalies, ensure_ascii=False))

    row_sections: list[tuple[str, dict[str, Any]]] = []
    for idx, row in df.head(500).iterrows():
        content = "; ".join(f"{column}={row[column]}" for column in df.columns)
        row_sections.append((content, {"row": int(idx) + 2, "kind": "csv_row"}))

    return "\n".join(summary_lines), metadata, row_sections
