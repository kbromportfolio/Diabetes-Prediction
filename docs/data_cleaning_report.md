# Data cleaning report

## Summary

- Input records: 2,000
- Exact duplicate rows removed: 1,256
- Records after deduplication: 744
- Records removed for negative predictor values: 0
- Records removed for missing or non-binary `Outcome`: 0
- Total records removed for invalid values: 0 (reason counts can overlap)
- Cleaned records: 744

## Cleaning decisions

- Removed exact duplicate rows, retaining the first occurrence.
- Coerced expected columns to numeric types; values that could not be parsed are counted and treated as missing.
- Replaced zero values in Glucose, BloodPressure, SkinThickness, Insulin, and BMI with missing values. Zero Pregnancies and zero `Outcome` are retained as valid values.
- Removed records with negative predictor values or a missing/non-binary `Outcome`.
- Preserved missing predictor values. Imputation is deferred to a training-only preprocessing pipeline to avoid data leakage.
- No IQR/outlier-based row removal was performed.

## Column audit

Missing values in the cleaned output include source blanks, parse failures, and recoded zero sentinels.

| Column | input_type | original_missing | parse_errors | raw_zero_values | zero_values_recoded | negative_values | cleaned_missing | output_type |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Pregnancies | int64 | 0 | 0 | 0 | 0 | 0 | 0 | Int64 |
| Glucose | int64 | 0 | 0 | 13 | 5 | 0 | 5 | Int64 |
| BloodPressure | int64 | 0 | 0 | 90 | 34 | 0 | 34 | Int64 |
| SkinThickness | int64 | 0 | 0 | 573 | 215 | 0 | 215 | Int64 |
| Insulin | int64 | 0 | 0 | 956 | 359 | 0 | 359 | Int64 |
| BMI | float64 | 0 | 0 | 28 | 10 | 0 | 10 | float64 |
| DiabetesPedigreeFunction | float64 | 0 | 0 | 0 | 0 | 0 | 0 | float64 |
| Age | int64 | 0 | 0 | 0 | 0 | 0 | 0 | Int64 |
| Outcome | int64 | 0 | 0 | 0 | 0 | 0 | 0 | int64 |

## Cleaned target distribution

| Outcome | Records |
| --- | --- |
| 0 | 491 |
| 1 | 253 |

## Output files

- Cleaned dataset: `data/cleaned/diabetes_cleaned.csv`
- Cleaning script: `scripts/clean_data.py`
