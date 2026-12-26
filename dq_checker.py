import json
import sys
import pandas as pd


def check_data_quality(csv_path: str, null_threshold: float = 0.1) -> dict:
    df = pd.read_csv(csv_path)
    report = {
        "file": csv_path,
        "rows": int(len(df)),
        "columns": int(len(df.columns)),
        "duplicate_rows": int(df.duplicated().sum()),
        "column_checks": {},
    }

    for col in df.columns:
        null_count = int(df[col].isna().sum())
        null_ratio = round(null_count / len(df), 3) if len(df) > 0 else 0
        status = "WARNING" if null_ratio > null_threshold else "OK"

        col_info = {
            "dtype": str(df[col].dtype),
            "null_count": null_count,
            "null_ratio": null_ratio,
            "status": status,
        }

        if pd.api.types.is_numeric_dtype(df[col]):
            q1, q3 = df[col].quantile(0.25), df[col].quantile(0.75)
            iqr = q3 - q1
            outliers = df[(df[col] < q1 - 1.5 * iqr) | (df[col] > q3 + 1.5 * iqr)]
            col_info["outlier_count"] = int(len(outliers))

        report["column_checks"][col] = col_info

    return report


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python dq_checker.py <path_to_csv>")
        sys.exit(1)

    result = check_data_quality(sys.argv[1])
    with open("quality_report.json", "w") as f:
        json.dump(result, f, indent=2)
    print("Report saved to quality_report.json")