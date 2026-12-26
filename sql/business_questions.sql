
-- Q1: Total delivered orders after cleaning (all 16 weeks)

SELECT
    COUNT(*) AS total_delivered_orders
FROM read_csv_auto('data/processed/orders_cleaned.csv')
WHERE status = 'DELIVERED'
  AND is_test = FALSE;

-- Q2: Net GMV by city since launch

WITH delivered_orders AS (
    SELECT
        order_id,
        city,
        gmv
    FROM read_csv_auto('data/processed/orders_cleaned.csv')
    WHERE status = 'DELIVERED'
      AND created_ist >= '2026-09-28 00:00:00+05:30'
),

refunds AS (
    SELECT
        REGEXP_REPLACE(order_id, '-R$', '') AS original_order_id,
        gmv AS refund_gmv
    FROM read_csv_auto('data/processed/orders_cleaned.csv')
    WHERE status = 'REFUNDED'
),

city_gmv AS (
    SELECT
        d.city,
        SUM(d.gmv) AS delivered_gmv,
        SUM(COALESCE(r.refund_gmv, 0)) AS refund_gmv
    FROM delivered_orders d
    LEFT JOIN refunds r
        ON d.order_id = r.original_order_id
    GROUP BY d.city
)

SELECT
    city,
    ROUND(delivered_gmv, 2) AS delivered_gmv,
    ROUND(ABS(refund_gmv), 2) AS refunded_gmv,
    ROUND(delivered_gmv + refund_gmv, 2) AS net_gmv
FROM city_gmv
ORDER BY net_gmv DESC;

-- Q3: Share of delivered orders that are night orders since launch

SELECT
    COUNT(*) AS total_delivered_orders,

    SUM(
        CASE
            WHEN EXTRACT(HOUR FROM created_ist) >= 0
             AND EXTRACT(HOUR FROM created_ist) < 4
            THEN 1
            ELSE 0
        END
    ) AS night_orders,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN EXTRACT(HOUR FROM created_ist) < 4
                THEN 1
                ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS night_order_percentage

FROM read_csv_auto('data/processed/orders_cleaned.csv')

WHERE status = 'DELIVERED'
  AND created_ist >= '2026-09-28 00:00:00+05:30';

-- Q4: Average GMV of night and day orders since launch

SELECT
    CASE
        WHEN EXTRACT(HOUR FROM created_ist) < 4
        THEN 'Night'
        ELSE 'Day'
    END AS period,

    COUNT(*) AS total_orders,

    ROUND(AVG(gmv), 2) AS average_order_value

FROM read_csv_auto('data/processed/orders_cleaned.csv')

WHERE status = 'DELIVERED'
  AND created_ist >= '2026-09-28 00:00:00+05:30'

GROUP BY period
ORDER BY
    CASE
        WHEN period = 'Night' THEN 1
        ELSE 2
    END;
print("\n===== QUESTION 4: AVERAGE ORDER VALUE =====")

query = """
SELECT
    CASE
        WHEN EXTRACT(HOUR FROM created_ist) < 4
        THEN 'Night'
        ELSE 'Day'
    END AS period,
    COUNT(*) AS total_orders,
    ROUND(AVG(gmv), 2) AS average_order_value
FROM read_csv_auto('data/processed/orders_cleaned.csv')
WHERE status = 'DELIVERED'
  AND created_ist >= '2026-09-28 00:00:00+05:30'
GROUP BY period
ORDER BY period;
"""

result = con.execute(query).fetchdf()
print(result)

-- Q5: On-time delivery percentage for night and day orders

SELECT
    CASE
        WHEN EXTRACT(HOUR FROM created_ist) < 4
        THEN 'Night'
        ELSE 'Day'
    END AS period,

    COUNT(*) AS total_orders,

    SUM(
        CASE
            WHEN delivered_minutes <= promised_minutes
            THEN 1
            ELSE 0
        END
    ) AS on_time_orders,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN delivered_minutes <= promised_minutes
                THEN 1
                ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS on_time_percentage

FROM read_csv_auto('data/processed/orders_cleaned.csv')

WHERE status = 'DELIVERED'
  AND created_ist >= '2026-09-28 00:00:00+05:30'

GROUP BY period;
-- QUESTION 6: CONTRIBUTION MARGIN PER ORDER

WITH delivered AS (
    SELECT
        order_id,
        created_ist,
        gmv,
        discount,
        delivery_fee,
        EXTRACT(HOUR FROM created_ist)::INTEGER AS order_hour,
        CASE
            WHEN EXTRACT(HOUR FROM created_ist) < 4 THEN 'Night'
            ELSE 'Day'
        END AS period
    FROM read_csv_auto('data/processed/orders_cleaned.csv')
    WHERE status = 'DELIVERED'
      AND is_test = FALSE
      AND created_ist >= TIMESTAMPTZ '2026-09-28 00:00:00+05:30'
),

rider_costs AS (
    SELECT hour, rider_cost_per_order AS rider_cost
    FROM read_csv_auto('data/raw/cost_rider_by_hour.csv')
),

order_contribution AS (
    SELECT
        d.order_id,
        d.period,
        (
            0.22 * (d.gmv - d.discount)
            + d.delivery_fee
            - r.rider_cost
            - 7.0
        ) AS contribution
    FROM delivered d
    JOIN rider_costs r
      ON d.order_hour = r.hour
),

refunds AS (
    SELECT
        REGEXP_REPLACE(order_id, '-R$', '') AS original_order_id,
        0.22 * gmv AS refund_adjustment
    FROM read_csv_auto('data/processed/orders_cleaned.csv')
    WHERE status = 'REFUNDED'
),

refund_totals AS (
    SELECT
        d.period,
        SUM(COALESCE(r.refund_adjustment, 0)) AS refund_adjustment
    FROM delivered d
    LEFT JOIN refunds r
      ON d.order_id = r.original_order_id
    GROUP BY d.period
),

base AS (
    SELECT
        period,
        COUNT(*) AS delivered_orders,
        SUM(contribution) AS contribution_before_refunds
    FROM order_contribution
    GROUP BY period
),

night_store_count AS (
    SELECT COUNT(*) AS enabled_stores
    FROM read_csv_auto('data/raw/stores.csv')
    WHERE night_enabled = TRUE
),

date_range AS (
    SELECT
        DATE_DIFF(
            'day',
            DATE '2026-09-28',
            MAX(created_ist)::DATE
        ) + 1 AS nights
    FROM read_csv_auto('data/processed/orders_cleaned.csv')
    WHERE created_ist >= TIMESTAMPTZ '2026-09-28 00:00:00+05:30'
),

fixed_cost AS (
    SELECT
        enabled_stores * nights * 2300.0 AS night_store_cost
    FROM night_store_count
    CROSS JOIN date_range
)

SELECT
    b.period,
    b.delivered_orders,
    ROUND(b.contribution_before_refunds, 2)
        AS contribution_before_refunds,
    ROUND(COALESCE(rt.refund_adjustment, 0), 2)
        AS refund_adjustment,
    ROUND(
        CASE
            WHEN b.period = 'Night' THEN fc.night_store_cost
            ELSE 0
        END, 2
    ) AS fixed_store_cost,
    ROUND(
        b.contribution_before_refunds
        + COALESCE(rt.refund_adjustment, 0)
        - CASE
            WHEN b.period = 'Night' THEN fc.night_store_cost
            ELSE 0
          END, 2
    ) AS final_contribution,
    ROUND(
        (
            b.contribution_before_refunds
            + COALESCE(rt.refund_adjustment, 0)
            - CASE
                WHEN b.period = 'Night' THEN fc.night_store_cost
                ELSE 0
              END
        ) / b.delivered_orders, 2
    ) AS contribution_per_order
FROM base b
LEFT JOIN refund_totals rt
    ON b.period = rt.period
CROSS JOIN fixed_cost fc
ORDER BY b.period;
-- QUESTION 7: CITY WITH MOST NEGATIVE NIGHT CONTRIBUTION

WITH delivered AS (
    SELECT
        order_id,
        city,
        store_id,
        gmv,
        discount,
        delivery_fee,
        EXTRACT(HOUR FROM created_ist)::INTEGER AS order_hour
    FROM read_csv_auto('data/processed/orders_cleaned.csv')
    WHERE status = 'DELIVERED'
      AND is_test = FALSE
      AND created_ist >= TIMESTAMPTZ '2026-09-28 00:00:00+05:30'
      AND EXTRACT(HOUR FROM created_ist) < 4
),

rider_costs AS (
    SELECT hour, rider_cost_per_order
    FROM read_csv_auto('data/raw/cost_rider_by_hour.csv')
),

refunds AS (
    SELECT
        REGEXP_REPLACE(order_id, '-R$', '') AS original_order_id,
        0.22 * gmv AS refund_adjustment
    FROM read_csv_auto('data/processed/orders_cleaned.csv')
    WHERE status = 'REFUNDED'
),

city_contribution AS (
    SELECT
        d.city,
        COUNT(*) AS night_orders,
        SUM(
            0.22 * (d.gmv - d.discount)
            + d.delivery_fee
            - r.rider_cost_per_order
            - 7.0
        ) AS contribution_before_refunds,
        SUM(COALESCE(f.refund_adjustment, 0)) AS refund_adjustment
    FROM delivered d
    JOIN rider_costs r
      ON d.order_hour = r.hour
    LEFT JOIN refunds f
      ON d.order_id = f.original_order_id
    GROUP BY d.city
),

city_store_cost AS (
    SELECT
        city,
        COUNT(*) * 57 * 2300.0 AS fixed_store_cost
    FROM read_csv_auto('data/raw/stores.csv')
    WHERE night_enabled = TRUE
    GROUP BY city
)

SELECT
    c.city,
    c.night_orders,
    ROUND(c.contribution_before_refunds, 2)
        AS contribution_before_refunds,
    ROUND(c.refund_adjustment, 2) AS refund_adjustment,
    ROUND(s.fixed_store_cost, 2) AS fixed_store_cost,
    ROUND(
        c.contribution_before_refunds
        + c.refund_adjustment
        - s.fixed_store_cost, 2
    ) AS final_contribution,
    ROUND(
        (
            c.contribution_before_refunds
            + c.refund_adjustment
            - s.fixed_store_cost
        ) / c.night_orders, 2
    ) AS contribution_per_night_order
FROM city_contribution c
JOIN city_store_cost s
  ON c.city = s.city
ORDER BY contribution_per_night_order ASC;
-- QUESTION 8: NIGHT REPEAT RATE

WITH customer_night_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders
    FROM read_csv_auto('data/processed/orders_cleaned.csv')
    WHERE status = 'DELIVERED'
      AND is_test = FALSE
      AND created_ist >= TIMESTAMPTZ '2026-09-28 00:00:00+05:30'
      AND EXTRACT(HOUR FROM created_ist) < 4
    GROUP BY customer_id
)

SELECT
    COUNT(*) AS customers_with_night_orders,
    SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END)
        AS repeat_night_customers,
    ROUND(
        100.0 * SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END)
        / COUNT(*),
        2
    ) AS night_repeat_rate_percentage
FROM customer_night_orders;
-- QUESTION 9: REFUND RATE NIGHT VS DAY

WITH delivered AS (
    SELECT
        order_id,
        gmv,
        CASE
            WHEN EXTRACT(HOUR FROM created_ist) < 4
            THEN 'Night'
            ELSE 'Day'
        END AS period
    FROM read_csv_auto('data/processed/orders_cleaned.csv')
    WHERE status = 'DELIVERED'
      AND is_test = FALSE
      AND created_ist >= TIMESTAMPTZ '2026-09-28 00:00:00+05:30'
),

refunds AS (
    SELECT
        REGEXP_REPLACE(order_id, '-R$', '') AS original_order_id,
        gmv AS refund_gmv
    FROM read_csv_auto('data/processed/orders_cleaned.csv')
    WHERE status = 'REFUNDED'
)

SELECT
    d.period,
    ROUND(SUM(d.gmv), 2) AS original_gmv,
    ROUND(ABS(SUM(COALESCE(r.refund_gmv, 0))), 2)
        AS refunded_gmv,
    ROUND(
        100.0 * ABS(SUM(COALESCE(r.refund_gmv, 0)))
        / SUM(d.gmv),
        2
    ) AS refund_rate_percentage
FROM delivered d
LEFT JOIN refunds r
    ON d.order_id = r.original_order_id
GROUP BY d.period
ORDER BY d.period;
-- QUESTION 10: DUPLICATE ORDER ROWS REMOVED

SELECT
    COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_rows_removed
FROM read_csv_auto('data/raw/orders.csv');
-- QUESTION 11: RAW ROWS WITH UTC TIMESTAMPS

SELECT
    COUNT(*) AS utc_timestamp_rows
FROM read_csv(
    'data/raw/orders.csv',
    all_varchar = TRUE
)
WHERE TRIM(created_at) LIKE '%Z';
-- QUESTION 12: EXPERIMENT ANALYSIS

WITH assignments AS (
    SELECT
        customer_id,
        experiment_group
    FROM read_csv_auto('data/raw/experiment_assignment.csv')
),

night_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_order_count
    FROM read_csv_auto('data/processed/orders_cleaned.csv')
    WHERE status = 'DELIVERED'
      AND is_test = FALSE
      AND created_ist >= TIMESTAMPTZ '2026-09-28 00:00:00+05:30'
      AND EXTRACT(HOUR FROM created_ist) < 4
    GROUP BY customer_id
),

customer_results AS (
    SELECT
        a.customer_id,
        a.experiment_group,
        COALESCE(n.night_order_count, 0) AS night_orders
    FROM assignments a
    LEFT JOIN night_orders n
        ON a.customer_id = n.customer_id
),

group_results AS (
    SELECT
        experiment_group,
        COUNT(*) AS assigned_users,
        SUM(night_orders) AS total_night_orders,
        AVG(night_orders) AS orders_per_assigned_user
    FROM customer_results
    GROUP BY experiment_group
)

SELECT
    experiment_group,
    assigned_users,
    total_night_orders,
    ROUND(orders_per_assigned_user, 4)
        AS orders_per_assigned_user
FROM group_results
ORDER BY experiment_group;