-- Advanced Segment & Plan Churn Analysis using CTEs and Window Functions
WITH segment_metrics AS (
    SELECT
        segment,
        plan_type,
        COUNT(DISTINCT customer_id) AS total_customers,
        SUM(churn_flag) AS churned_customers,
        ROUND(AVG(churn_flag) * 100.0, 2) AS churn_rate_pct,
        ROUND(SUM(revenue_at_risk), 2) AS revenue_at_risk,
        ROUND(AVG(engagement_score), 2) AS avg_engagement
    FROM churn_retention_clean
    GROUP BY segment, plan_type
)
SELECT
    segment,
    plan_type,
    total_customers,
    churned_customers,
    churn_rate_pct,
    revenue_at_risk,
    ROUND(
        revenue_at_risk * 100.0 / NULLIF(SUM(revenue_at_risk) OVER (), 0),
        2
    ) AS pct_of_total_risk,
    RANK() OVER (ORDER BY revenue_at_risk DESC) AS risk_rank,
    avg_engagement
FROM segment_metrics
ORDER BY risk_rank;
