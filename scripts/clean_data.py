from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data" / "raw" / "Raw_data_diabetes.csv"
CLEANED_PATH = ROOT / "data" / "cleaned" / "diabetes_cleaned.csv"
REPORT_PATH = ROOT / "docs" / "data_cleaning_report.md"

COLUMNS = [
    "Pregnancies",
    "Glucose",
    "BloodPressure",
    "SkinThickness",
    "Insulin",
    "BMI",
    "DiabetesPedigreeFunction",
    "Age",
    "Outcome",
]
OUTCOME_COLUMN = "Outcome"
INTEGER_COLUMNS = [
    "Pregnancies",
    "Glucose",
    "BloodPressure",
    "SkinThickness",
    "Insulin",
    "Age",
]
FLOAT_COLUMNS = ["BMI", "DiabetesPedigreeFunction"]
PREDICTOR_COLUMNS = [column for column in COLUMNS if column != OUTCOME_COLUMN]
ZERO_AS_MISSING_COLUMNS = [
    "Glucose",
    "BloodPressure",
    "SkinThickness",
    "Insulin",
    "BMI",
]


def clean_dataset(
    raw: pd.DataFrame,
) -> tuple[pd.DataFrame, dict[str, int], pd.DataFrame]:
    missing_columns = sorted(set(COLUMNS) - set(raw.columns))
    unexpected_columns = sorted(set(raw.columns) - set(COLUMNS))
    if missing_columns or unexpected_columns:
        raise ValueError(
            "Unexpected dataset schema. "
            f"Missing columns: {missing_columns}; unexpected columns: {unexpected_columns}"
        )

    original_missing = raw.isna().sum()
    original_dtypes = raw.dtypes.astype(str)
    parse_errors = {}
    converted = raw.copy()
    for column in COLUMNS:
        numeric_values = pd.to_numeric(raw[column], errors="coerce")
        parse_errors[column] = int(
            (raw[column].notna() & numeric_values.isna()).sum()
        )
        converted[column] = numeric_values

    duplicate_mask = raw.duplicated()
    duplicate_rows_removed = int(duplicate_mask.sum())
    converted = converted.loc[~duplicate_mask].copy()

    zero_values = {
        column: int(converted[column].eq(0).sum())
        for column in ZERO_AS_MISSING_COLUMNS
    }
    for column in ZERO_AS_MISSING_COLUMNS:
        converted[column] = converted[column].mask(converted[column].eq(0))

    negative_value_counts = converted[PREDICTOR_COLUMNS].lt(0).sum()
    negative_row_mask = (
        converted[PREDICTOR_COLUMNS].lt(0).fillna(False).any(axis=1)
    )
    invalid_outcome_mask = ~converted[OUTCOME_COLUMN].isin([0, 1])
    rows_removed_invalid = int((negative_row_mask | invalid_outcome_mask).sum())
    rows_removed_negative = int(negative_row_mask.sum())
    rows_removed_invalid_outcome = int(invalid_outcome_mask.sum())

    cleaned = converted.loc[~(negative_row_mask | invalid_outcome_mask)].copy()
    for column in INTEGER_COLUMNS:
        cleaned[column] = cleaned[column].astype("Int64")
    for column in FLOAT_COLUMNS:
        cleaned[column] = cleaned[column].astype("float64")
    cleaned[OUTCOME_COLUMN] = cleaned[OUTCOME_COLUMN].astype("int64")
    cleaned = cleaned[COLUMNS]

    if cleaned[PREDICTOR_COLUMNS].lt(0).any().any():
        raise AssertionError("Negative predictor values remain after cleaning.")
    if not cleaned[OUTCOME_COLUMN].isin([0, 1]).all():
        raise AssertionError("Unexpected target labels remain after cleaning.")

    audit = pd.DataFrame(
        {
            "input_type": original_dtypes,
            "original_missing": original_missing,
            "parse_errors": pd.Series(parse_errors),
            "raw_zero_values": raw[ZERO_AS_MISSING_COLUMNS]
            .eq(0)
            .sum()
            .reindex(COLUMNS, fill_value=0),
            "zero_values_recoded": pd.Series(
                {column: zero_values.get(column, 0) for column in COLUMNS}
            ),
            "negative_values": negative_value_counts.reindex(COLUMNS, fill_value=0),
            "cleaned_missing": cleaned.isna().sum(),
            "output_type": cleaned.dtypes.astype(str),
        },
        index=COLUMNS,
    )
    summary = {
        "input_rows": len(raw),
        "duplicate_rows_removed": duplicate_rows_removed,
        "rows_after_deduplication": len(raw) - duplicate_rows_removed,
        "rows_removed_negative_predictors": rows_removed_negative,
        "rows_removed_invalid_outcome": rows_removed_invalid_outcome,
        "rows_removed_invalid_total": rows_removed_invalid,
        "output_rows": len(cleaned),
    }
    return cleaned, summary, audit


def markdown_table(headers: list[str], rows: list[list[str]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    lines.extend("| " + " | ".join(row) + " |" for row in rows)
    return "\n".join(lines)


def build_report(
    cleaned: pd.DataFrame, summary: dict[str, int], audit: pd.DataFrame
) -> str:
    audit_headers = ["Column", *audit.columns.tolist()]
    audit_rows = [
        [column, *(str(value) for value in audit.loc[column].tolist())]
        for column in audit.index
    ]
    class_counts = cleaned[OUTCOME_COLUMN].value_counts().sort_index()
    class_rows = [[str(label), str(int(count))] for label, count in class_counts.items()]

    lines = [
        "# Data cleaning report",
        "",
        "## Summary",
        "",
        f"- Input records: {summary['input_rows']:,}",
        f"- Exact duplicate rows removed: {summary['duplicate_rows_removed']:,}",
        f"- Records after deduplication: {summary['rows_after_deduplication']:,}",
        (
            "- Records removed for negative predictor values: "
            f"{summary['rows_removed_negative_predictors']:,}"
        ),
        (
            "- Records removed for missing or non-binary `Outcome`: "
            f"{summary['rows_removed_invalid_outcome']:,}"
        ),
        (
            "- Total records removed for invalid values: "
            f"{summary['rows_removed_invalid_total']:,} "
            "(reason counts can overlap)"
        ),
        f"- Cleaned records: {summary['output_rows']:,}",
        "",
        "## Cleaning decisions",
        "",
        "- Removed exact duplicate rows, retaining the first occurrence.",
        (
            "- Coerced expected columns to numeric types; values that could not be "
            "parsed are counted and treated as missing."
        ),
        (
            "- Replaced zero values in Glucose, BloodPressure, SkinThickness, "
            "Insulin, and BMI with missing values. Zero Pregnancies and zero "
            "`Outcome` are retained as valid values."
        ),
        (
            "- Removed records with negative predictor values or a missing/"
            "non-binary `Outcome`."
        ),
        (
            "- Preserved missing predictor values. Imputation is deferred to a "
            "training-only preprocessing pipeline to avoid data leakage."
        ),
        "- No IQR/outlier-based row removal was performed.",
        "",
        "## Column audit",
        "",
        "Missing values in the cleaned output include source blanks, parse failures, "
        "and recoded zero sentinels.",
        "",
        markdown_table(audit_headers, audit_rows),
        "",
        "## Cleaned target distribution",
        "",
        markdown_table(["Outcome", "Records"], class_rows),
        "",
        "## Output files",
        "",
        "- Cleaned dataset: `data/cleaned/diabetes_cleaned.csv`",
        "- Cleaning script: `scripts/clean_data.py`",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    raw = pd.read_csv(RAW_PATH)
    cleaned, summary, audit = clean_dataset(raw)

    CLEANED_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(CLEANED_PATH, index=False)
    REPORT_PATH.write_text(
        build_report(cleaned, summary, audit),
        encoding="utf-8",
    )

    print(f"Cleaned dataset: {CLEANED_PATH}")
    print(f"Cleaning report: {REPORT_PATH}")
    print(f"Rows: {summary['input_rows']:,} -> {summary['output_rows']:,}")
    print(f"Exact duplicate rows removed: {summary['duplicate_rows_removed']:,}")


if __name__ == "__main__":
    main()
