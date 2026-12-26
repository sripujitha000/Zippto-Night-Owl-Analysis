
# Zippto Night Owl Analytics
## Business Analysis Report

**Project:** Night Owl Data Analyst Project  
**Analysis Period:** 3 August – 23 November 2026  
**Night Delivery Launch:** 28 September 2026

---

## 1. Executive Summary

This project analyses Zippto's night delivery performance after its launch on 28 September 2026.

The analysis covers delivered orders, GMV, average order value, delivery performance, contribution margin, customer repeat behaviour, refunds, and the free-delivery experiment.

A total of 316,981 delivered orders were recorded across the full 16-week dataset after cleaning.

Since launch, night orders represented 16.89% of delivered orders. Night customers showed strong repeat behaviour, with an 85.72% repeat rate.

However, night delivery generated a negative contribution of ₹25.62 per order after refunds and fixed night-store costs.

---

## 2. Data Cleaning

The following cleaning activities were performed:

- Standardised city names.
- Converted UTC timestamps into IST.
- Removed 3,702 duplicate order rows.
- Removed test orders.
- Retained delivered and refund records for the appropriate analysis.
- Linked refund records to their original orders.
- Verified cleaned data using Python and DuckDB.

Raw rows with UTC timestamps: 102,224.

Final delivered orders after cleaning: 316,981.

---

## 3. Business Analysis Results

| Question | Result |
|---|---|
| Delivered orders after cleaning | 316,981 |
| Highest net GMV city | Bengaluru |
| Night order share since launch | 16.89% |
| Day average order value | ₹575.30 |
| Night average order value | ₹475.08 |
| Day on-time delivery | 66.58% |
| Night on-time delivery | 80.31% |
| Day contribution per order | ₹94.88 |
| Night contribution per order | -₹25.62 |
| Most negative night contribution city | Hyderabad |
| Night repeat rate | 85.72% |
| Day refund rate | 1.81% |
| Night refund rate | 2.72% |
| Duplicate rows removed | 3,702 |
| UTC timestamp rows | 102,224 |
| Free-delivery experiment lift | +14.85% |

---

## 4. Key Business Insights

### Night delivery demand
Night orders account for 16.89% of delivered orders since launch.

### Customer retention
The night repeat rate is 85.72%, indicating strong repeat ordering among customers who have used night delivery.

### Delivery performance
Night on-time delivery is 80.31%, compared with 66.58% during the day.

### Profitability
Night contribution is negative at ₹25.62 per order after accounting for fixed store costs and refunds.

### City performance
Hyderabad has the most negative night contribution per order at -₹56.49.

### Refunds
Night refund rate is 2.72%, compared with 1.81% during the day.

### Experiment
The free-delivery group recorded 0.7467 night orders per assigned user, compared with 0.6501 for the control group, an observed lift of 14.85%.

---

## 5. Business Recommendations

1. Review night-store operating costs, particularly in Hyderabad and Gurugram.
2. Investigate the reasons behind higher night refund rates.
3. Maintain focus on night delivery reliability.
4. Evaluate free-delivery promotions using both incremental orders and profitability.
5. Review store-level demand to improve the allocation of night operating resources.

---

## 6. Conclusion

The analysis shows that Zippto's night delivery service has encouraging customer repeat behaviour and better on-time delivery performance than day delivery.

However, the negative night contribution margin indicates that the current cost structure needs further evaluation.

A balanced strategy focusing on customer experience, refund reduction, and operating efficiency can help improve the sustainability of night delivery.

---

## 7. Tools and Technologies

- Python
- Pandas
- DuckDB
- SQL
- Streamlit
- Plotly
- VS Code
