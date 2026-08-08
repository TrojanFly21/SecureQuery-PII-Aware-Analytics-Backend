import re
from typing import Any

import pandas as pd


class AnalyticsError(Exception):
    pass


class UnsupportedAnalyticsQuestion(AnalyticsError):
    pass


class PIIViolation(AnalyticsError):
    pass


class AnalyticsService:
    """Performs deterministic, PII-safe analytics without sending data to an LLM."""

    OPERATION_PATTERNS = {
        "row_count": [r"how many rows", r"number of rows", r"row count", r"how many records", r"record count"],
        "column_count": [r"how many columns", r"number of columns", r"column count"],
        "missing_count": [r"missing values", r"null values", r"number of nulls", r"how many null"],
        "unique_count": [r"unique values", r"distinct values", r"number of unique", r"how many unique"],
        "mean": [r"average", r"mean"],
        "median": [r"median"],
        "sum": [r"total", r"sum"],
        "min": [r"minimum", r"min(?:imum)? value", r"lowest", r"smallest"],
        "max": [r"maximum", r"max(?:imum)? value", r"highest", r"largest"],
        "count": [r"count of", r"count .* in", r"how many .* in"],
        "duplicate_count": [r"duplicate rows", r"duplicated rows", r"duplicate count"],
    }

    def load_dataset(self, file_path: str) -> pd.DataFrame:
        if file_path.endswith(".csv"):
            return pd.read_csv(file_path)
        return pd.read_excel(file_path)

    def generate_dataset_summary(self, df: pd.DataFrame) -> str:
        summary = [f"Rows: {len(df)}", f"Columns: {list(df.columns)}", "\nColumn Statistics:\n"]
        summary.append(str(df.describe(include="all")))
        return "\n".join(summary)

    def prepare_context(self, file_path: str):
        return self.generate_dataset_summary(self.load_dataset(file_path))

    @staticmethod
    def _normalise(text: str) -> str:
        return re.sub(r"\s+", " ", text.strip().lower())

    @staticmethod
    def _safe_columns(df: pd.DataFrame, pii_columns: dict[str, Any]) -> list[str]:
        return [str(c) for c in df.columns if str(c) not in pii_columns]

    def _detect_operation(self, question: str) -> str:
        for operation, patterns in self.OPERATION_PATTERNS.items():
            if any(re.search(pattern, question) for pattern in patterns):
                return operation
        raise UnsupportedAnalyticsQuestion(
            "Only supported analytical questions are allowed: row/column count, "
            "missing values, unique values, count, sum, average, median, min, max, "
            "and duplicate rows."
        )

    def _find_column(self, question: str, columns: list[str]) -> str | None:
        # Longest column names first avoids matching a short name inside a longer name.
        ordered = sorted(columns, key=len, reverse=True)
        lower_question = question.lower()
        for column in ordered:
            if re.search(rf"(?<!\w){re.escape(column.lower())}(?!\w)", lower_question):
                return column
        return None

    def _require_safe_column(self, column: str | None, pii_columns: dict[str, Any]):
        if column is not None and column in pii_columns:
            raise PIIViolation(
                f"Analytics on PII column '{column}' is not permitted. "
                "Choose a non-PII column."
            )

    def answer_question(
        self,
        df: pd.DataFrame,
        question: str,
        pii_columns: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        pii_columns = pii_columns or {}
        question = self._normalise(question)
        operation = self._detect_operation(question)
        safe_columns = self._safe_columns(df, pii_columns)

        if not safe_columns and operation not in {"row_count", "column_count", "duplicate_count"}:
            raise PIIViolation("No non-PII columns are available for this analytical operation.")

        column = self._find_column(question, list(df.columns))
        self._require_safe_column(column, pii_columns)

        if operation in {"mean", "median", "sum", "min", "max"} and not column:
            raise UnsupportedAnalyticsQuestion(
                f"Please specify a non-PII numeric column for {operation}."
            )

        if operation in {"count", "missing_count", "unique_count"} and not column:
            raise UnsupportedAnalyticsQuestion(
                f"Please specify a column for {operation}."
            )

        if operation == "row_count":
            answer = len(df)
            column = None
        elif operation == "column_count":
            answer = len(safe_columns)
            column = None
        elif operation == "duplicate_count":
            # Duplicate rows are calculated on non-PII columns only.
            answer = int(df[safe_columns].duplicated().sum()) if safe_columns else 0
            column = None
        elif operation == "missing_count":
            answer = int(df[column].isna().sum())
        elif operation == "unique_count":
            answer = int(df[column].nunique(dropna=True))
        elif operation == "count":
            answer = int(df[column].count())
        else:
            numeric = pd.to_numeric(df[column], errors="coerce").dropna()
            if numeric.empty:
                raise UnsupportedAnalyticsQuestion(
                    f"Column '{column}' does not contain numeric values for {operation}."
                )
            calculations = {
                "mean": numeric.mean,
                "median": numeric.median,
                "sum": numeric.sum,
                "min": numeric.min,
                "max": numeric.max,
            }
            answer = float(calculations[operation]())

        if isinstance(answer, float) and answer.is_integer():
            answer = int(answer)

        return {
            "question": question,
            "question_type": "analytical",
            "operation": operation,
            "column": column,
            "answer": answer,
            "pii_safe": True,
            "message": "Calculated locally from the sanitized dataset; no dataset values were sent to an LLM.",
        }
