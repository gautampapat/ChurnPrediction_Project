# 🎯 EventLabs — Intervention Strategy & Product Decisions
### Based on executed notebook outputs | Tuned Logistic Regression | 19,889 users

---

## 📌 Model Performance (Baseline)

| Metric | Value |
|--------|-------|
| Accuracy | 0.9372 |
| F1 Score | 0.8424 |
| ROC-AUC | **0.9806** |
| Churn prob range | 0.000 → 0.999 |

The model is highly calibrated — churn probabilities span the full range,
meaning the 4-bucket risk tiers are meaningfully populated, not clustered.

---

## 🪣 Risk Bucket Distribution (Actual Output)

| Bucket | Users | % | Actual Churn Rate | Action |
|--------|-------|---|-------------------|--------|
| 🟢 Safe | 647 | 16.3% | 13.4% | No intervention |
| 🟡 Watch | 191 | 4.8% | 43.5% | Soft poll nudge |
| 🟠 At Risk | 200 | 5.0% | 76.0% | Active re-engagement |
| 🔴 Critical | **2,940** | **73.9%** | **98.9%** | Urgent retention blast |

> **The Critical bucket is the dominant finding.**
> 73.9% of users fall here with a near-perfect actual churn rate of 98.9%.
> This tells us the platform has a severe drop-off problem, not a marginal one.
> The model is correctly identifying these users — this isn't a false alarm.

---

## 🎯 Recommended Strategies (What To Actually Do)

### Strategy 1 — Fix the Threshold First (Immediate)

The default 0.50 threshold is wrong. Both the **F1-optimal** and
**cost-optimal** threshold came out identically at **0.40**.

```
At threshold 0.40:
  Caught churners  : 3,100
  False alarms     : 110
  Missed churners  : 130
  Total cost       : $11,150
```

Lowering from 0.50 → 0.40 catches significantly more churners at a
very low false alarm rate (110 false alarms vs 3,100 correct catches).
This is a one-line config change with the highest immediate ROI.

---

### Strategy 2 — Pre-Event Is the Highest-ROI Intervention Window

From the join timing analysis:

| Join Category | Safe | Watch | At Risk | Critical |
|--------------|------|-------|---------|----------|
| Never Joined (0) | 0 | 0 | 0 | **2,288** |
| Very Early (1) | 194 | 50 | 49 | 174 |
| On Time (2) | 77 | 18 | 14 | 61 |
| Moderate Delay (3) | 76 | 30 | 24 | 77 |
| Late (4) | 300 | 93 | 113 | 340 |

**2,288 out of 2,940 Critical users never joined at all.**
They were already lost before the webinar started.
Live interventions cannot help these people — only pre-event actions can.

**What to do:**
- T-24h: Send reminder to all users with `early_interest == 0`
- T-1h: Push notification to predicted high-churn users
- T-0: Auto re-send join link to users not yet in the session

---

### Strategy 3 — Intervention Budget is $15,195 for ~402 Saves

```
Total intervention cost (test set) : $15,195.50
Estimated realistic saves          : ~402 users
Cost per save                      : ~$37.71
Users needing NO intervention      : 647 (16.3%)
```

At $37.71 per save, the business case depends on the value of a retained
attendee. If sponsor impression value per user exceeds ~$38, every
intervention pays for itself. If not, prioritise only the At Risk bucket
(76% actual churn rate, $400 total cost, high precision) before spending
on Critical users who may be unrecoverable in real-time.

---

### Strategy 4 — Model Is Fair Across Devices and Connection Quality

Fairness audit passed within the 10% tolerance threshold:

```
DEVICE:
  device_0   FPR=0.107  FNR=0.052
  device_1   FPR=0.102  FNR=0.048
  device_2   FPR=0.112  FNR=0.057
  FPR range: 0.010 → ✅ Fair
  FNR range: 0.009 → ✅ Fair

CONNECTION QUALITY:
  Poor       FPR=0.127  FNR=0.048
  Medium     FPR=0.103  FNR=0.054
  Good       FPR=0.105  FNR=0.053
  FPR range: 0.024 → ✅ Fair
  FNR range: 0.006 → ✅ Fair
```

No group is being systematically over-intervened or under-served.
Poor-connection users have a slightly elevated FPR (0.127 vs 0.103)
but it stays within tolerance — worth monitoring as dataset grows.

---

### Strategy 5 — Join Timing Is the Biggest Segment Error Gap

This is the one segment where the model shows a meaningful performance gap:

| Join Category | F1 | FNR | Note |
|--------------|----|-----|------|
| Never Joined (0) | **1.000** | 0.000 | Perfect — all are Critical |
| Very Early (1) | 0.865 | 0.160 | Struggles most |
| On Time (2) | 0.882 | 0.174 | Second worst |
| Moderate Delay (3) | 0.848 | 0.207 | Worst FNR |
| Late (4) | 0.858 | 0.185 | Poor |

Users who join at any timing *other than never* are harder to classify.
The FNR of 0.207 for moderate-delay users means 1 in 5 actual churners
in that segment are missed entirely. These users joined, showed some
activity, but still dropped — and the model missed them.

**What to do:** For users in join categories 3 and 4, apply a flat
+0.08 churn probability adjustment to compensate for the systematic
under-prediction.

---

### Strategy 6 — Registrant Role 3 Has the Highest False Alarm Rate

```
role_3  FPR=0.156  (vs avg ~0.090 across other roles)
```

Role 3 users are getting disproportionately flagged as churners when they
are actually engaged. Identify which registrant role encodes to `3` in
your dataset and apply a higher threshold (0.50 instead of 0.40) for
that group specifically to reduce wasted interventions.

---

## 📊 Live Dashboard Snapshot (Test Set = 20% of Data)

```
Total Attendees        : 3,978
Predicted Engaged      : 838   (21.1%)
Predicted to Churn     : 3,140 (78.9%)
Avg Churn Probability  : 78.58%

🟢 Safe     : 647  (16.3%)
🟡 Watch    : 191  (4.8%)
🟠 At Risk  : 200  (5.0%)
🔴 Critical : 2,940 (73.9%)
```

The 78.58% average churn probability is the headline number for EventLabs
leadership. Nearly 4 in 5 users are predicted to churn — this is a
platform-level engagement problem, not a per-user edge case.

---

## 🚀 Prioritised Action Plan

### Tier 1 — Do Immediately (this week)
1. **Lower the threshold to 0.40** — one config change, catches 3,100 churners vs missing 130
2. **Deploy 4-bucket risk scoring** to the organiser dashboard
3. **Automate pre-event emails** for `early_interest == 0` users at T-24h

### Tier 2 — Next Sprint
4. Apply **+0.08 churn prob adjustment** for join_time_category 3 and 4 users
5. Apply **higher threshold (0.50) for role_3** to cut false alarms for that group
6. Route **poor-connection users** to text-only recap instead of video-heavy content

### Tier 3 — Roadmap
7. **A/B test** with 10% holdout control group to measure true intervention lift
8. **Integrate watch-time regression** (Task 2) for dual-score decisions
9. **Monthly retraining** with new webinar data to prevent model drift

---

## ⚠️ What Not To Do

- Do not fire all 2,940 Critical interventions at once — stagger in batches of 20–30
- Do not repeat the same message to the same user — escalate on second trigger
- Do not report 93.7% accuracy to stakeholders — the class imbalance (16k vs 3.7k) makes this meaningless; always use F1 (0.84) and ROC-AUC (0.98)
- Do not skip the A/B test — without a control group you cannot prove interventions actually work

---

## 📁 Files

| File | Description |
|------|-------------|
| `intervention_strategy.ipynb` | Executed notebook with all outputs |
| `eventlabs_webinar_dataset.xlsx` | Raw dataset (19,889 users, 32 columns) |

---

*EventLabs Intervention Strategy | Churn Model: Logistic Regression C=0.1, l2, class_weight={0:1, 1:2} | ROC-AUC: 0.9806*
