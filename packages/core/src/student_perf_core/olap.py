"""OLAP-агрегации по датасету успеваемости (срезы/куб)."""

from __future__ import annotations

import pandas as pd

from .model_service import load_training_data

# Измерения, доступные для срезов (категориальные/шкальные признаки).
DIMENSIONS = [
    "Student Age",
    "Sex",
    "Graduated high-school type",
    "Scholarship type",
    "Additional work",
    "Regular artistic or sports activity",
    "Do you have a partner",
    "Total salary if available",
    "Transportation to the university",
    "Accommodation type in Cyprus",
    "Mother's education",
    "Father's education",
    "Number of sisters/brothers",
    "Parental status",
    "Mother's occupation",
    "Father's occupation",
    "Weekly study hours",
    "Reading frequency (non-scientific)",
    "Reading frequency (scientific)",
    "Attendance to the seminars/conferences related to the department",
    "Impact of your projects/activities on your success",
    "Attendance to classes",
    "Preparation to midterm exams 1",
    "Preparation to midterm exams 2",
    "Taking notes in classes",
    "Listening in classes",
    "Discussion improves my interest and success in the course",
    "Flip-classroom",
]

MEASURES = [
    "Cumulative grade point average in the last semester (/4.00)",
    "Expected Cumulative grade point average in the graduation (/4.00)",
    "GRADE",
]

AGGREGATIONS = {
    "mean": "Среднее",
    "count": "Количество",
    "min": "Минимум",
    "max": "Максимум",
}


def available_dimensions(data: pd.DataFrame | None = None) -> list[str]:
    data = load_training_data() if data is None else data
    return [name for name in DIMENSIONS if name in data.columns]


def available_measures(data: pd.DataFrame | None = None) -> list[str]:
    data = load_training_data() if data is None else data
    return [name for name in MEASURES if name in data.columns]


def aggregate(
    row_dim: str,
    measure: str,
    agg: str = "mean",
    col_dim: str | None = None,
    data: pd.DataFrame | None = None,
) -> dict:
    """Строит OLAP-срез: строки = row_dim, опционально столбцы = col_dim."""
    data = load_training_data() if data is None else data
    if row_dim not in data.columns:
        raise ValueError(f"Неизвестное измерение: {row_dim}")
    if measure not in data.columns:
        raise ValueError(f"Неизвестная мера: {measure}")
    if agg not in AGGREGATIONS:
        raise ValueError(f"Неизвестная агрегация: {agg}")
    if col_dim and col_dim == row_dim:
        col_dim = None

    if col_dim and col_dim in data.columns:
        pivot = pd.pivot_table(
            data,
            index=row_dim,
            columns=col_dim,
            values=measure,
            aggfunc=agg,
            dropna=False,
        )
        pivot = pivot.sort_index()
        pivot = pivot.reindex(sorted(pivot.columns), axis=1)
        row_labels = [str(int(v)) if float(v).is_integer() else str(v) for v in pivot.index]
        col_labels = [str(int(v)) if float(v).is_integer() else str(v) for v in pivot.columns]
        cells = []
        for row in pivot.itertuples(index=False, name=None):
            cells.append([None if pd.isna(v) else round(float(v), 3) for v in row])
        # totals per row
        row_totals = []
        for _, row in pivot.iterrows():
            series = row.dropna()
            if series.empty:
                row_totals.append(None)
            elif agg == "count":
                row_totals.append(round(float(series.sum()), 3))
            else:
                row_totals.append(round(float(series.mean()), 3))
    else:
        grouped = data.groupby(row_dim, dropna=False)[measure]
        func = agg
        series = getattr(grouped, func)()
        series = series.sort_index()
        row_labels = [str(int(v)) if float(v).is_integer() else str(v) for v in series.index]
        col_labels = [AGGREGATIONS[agg]]
        cells = [[None if pd.isna(v) else round(float(v), 3)] for v in series.values]
        row_totals = [row[0] for row in cells]

    # summary for chart (single-series): use row totals / main values
    chart_labels = row_labels
    if col_dim and col_dim in data.columns:
        # chart shows overall aggregation per row dimension
        overall = getattr(data.groupby(row_dim)[measure], agg)().sort_index()
        chart_values = [round(float(v), 3) for v in overall.values]
    else:
        chart_values = [v if v is not None else 0.0 for v in row_totals]

    return {
        "rowDim": row_dim,
        "colDim": col_dim or "",
        "measure": measure,
        "agg": agg,
        "aggTitle": AGGREGATIONS[agg],
        "rowLabels": row_labels,
        "colLabels": col_labels,
        "cells": cells,
        "rowTotals": row_totals,
        "chartLabels": chart_labels,
        "chartValues": chart_values,
    }
