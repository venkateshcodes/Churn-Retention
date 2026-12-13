import sqlite3
from pathlib import Path
import pandas as pd
from scipy import stats

SQL_PATH = Path(__file__).resolve().parents[1] / "sql" / "05_advanced_window_analysis.sql"


def run_statistical_tests(df: pd.DataFrame) -> dict:
    """Run Chi-square and Welch's t-tests on churn drivers."""
    results = {"chi_square": [], "t_tests": []}

    for col in ["segment", "engagement_band", "tenure_band", "plan_type"]:
        if col in df.columns and df[col].nunique() > 1 and df["churn_flag"].nunique() > 1:
            ct = pd.crosstab(df[col], df["churn_flag"])
            chi2, p_val, dof, _ = stats.chi2_contingency(ct)
            results["chi_square"].append({
                "Feature": col,
                "Chi2 Statistic": round(float(chi2), 3),
                "Degrees of Freedom": int(dof),
                "P-Value": round(float(p_val), 6),
                "Significant (p < 0.05)": "Yes" if p_val < 0.05 else "No",
            })

    churned = df[df["churn_flag"] == 1]
    retained = df[df["churn_flag"] == 0]

    for metric in ["engagement_score", "tenure_days", "sessions_last_30d", "revenue"]:
        if metric in df.columns and len(churned) > 1 and len(retained) > 1:
            t_stat, p_val = stats.ttest_ind(
                churned[metric].dropna(),
                retained[metric].dropna(),
                equal_var=False,
            )
            results["t_tests"].append({
                "Metric": metric,
                "Churned Mean": round(float(churned[metric].mean()), 2),
                "Retained Mean": round(float(retained[metric].mean()), 2),
                "T-Statistic": round(float(t_stat), 3),
                "P-Value": round(float(p_val), 6),
                "Significant (p < 0.05)": "Yes" if p_val < 0.05 else "No",
            })

    return results


def run_sql_window_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Execute the CTE + Window Function SQL query in an in-memory SQLite DB."""
    query = SQL_PATH.read_text(encoding="utf-8")
    with sqlite3.connect(":memory:") as con:
        df.to_sql("churn_retention_clean", con, index=False, if_exists="replace")
        return pd.read_sql_query(query, con)
