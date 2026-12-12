"""Predict whether a TTC subway delay is a LONG delay (>= 5 minutes).

Run from the repo root:   python ml/train_model.py
Uses only things known when the delay is reported (time, day, month, line, bound, station).
The delay Code is NOT used because it is the cause, which is only known after the event.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score, roc_curve
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "ttc-subway-delays-2025.csv"
OUT = ROOT / "ml"
LONG_MIN = 5          # a delay of this many minutes or more counts as "long"
SEED = 42

# 1. Load and keep the same rows as the dashboard (3 main lines, delays of 1+ minute)
df = pd.read_csv(DATA)
df = df[df["Line"].isin(["YU", "BD", "SHP"]) & (df["Min Delay"] >= 1)].copy()
df["Date"] = pd.to_datetime(df["Date"])
df = df.sort_values(["Date", "Time"]).reset_index(drop=True)

# 2. Features (all known when the delay is reported)
df["hour"] = df["Time"].str[:2].astype(int)
df["month"] = df["Date"].dt.month
df["weekday"] = df["Date"].dt.dayofweek
df["bound"] = df["Bound"].fillna("unknown")
top_stations = df["Station"].value_counts().head(40).index
df["station"] = df["Station"].where(df["Station"].isin(top_stations), "OTHER")
df["is_long"] = (df["Min Delay"] >= LONG_MIN).astype(int)

FEATURES = ["hour", "month", "weekday", "Line", "bound", "station"]
CATEGORICAL = ["month", "weekday", "Line", "bound", "station", "hour"]
X, y = df[FEATURES], df["is_long"]

# 3. Split by time: train on the first 80% of the year, test on the last 20%
cut = int(len(df) * 0.8)
X_train, X_test, y_train, y_test = X.iloc[:cut], X.iloc[cut:], y.iloc[:cut], y.iloc[cut:]
print(f"Rows: {len(df)} | train {len(X_train)} (to {df['Date'].iloc[cut-1].date()}) | test {len(X_test)}")
print(f"Long delays (>= {LONG_MIN} min): train {y_train.mean():.1%}, test {y_test.mean():.1%}")

prep = ColumnTransformer([("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL)])
models = {
    "Baseline (always predict the majority class)": DummyClassifier(strategy="prior"),
    "Logistic regression": LogisticRegression(max_iter=1000),
    "Random forest": RandomForestClassifier(n_estimators=200, min_samples_leaf=20,
                                            random_state=SEED, n_jobs=-1),
}

# 4. Train, score, compare
lines, curves = [], {}
for name, model in models.items():
    pipe = Pipeline([("prep", prep), ("model", model)]).fit(X_train, y_train)
    proba = pipe.predict_proba(X_test)[:, 1]
    acc = accuracy_score(y_test, pipe.predict(X_test))
    auc = roc_auc_score(y_test, proba)
    curves[name] = roc_curve(y_test, proba)
    lines.append(f"{name}: accuracy {acc:.3f}, ROC AUC {auc:.3f}")
    print(lines[-1])

(OUT / "results.txt").write_text("\n".join(lines) + "\n")

# 5. Chart
plt.figure(figsize=(6, 5))
for name, (fpr, tpr, _) in curves.items():
    plt.plot(fpr, tpr, label=name.split(" (")[0])
plt.plot([0, 1], [0, 1], "k--", alpha=0.3)
plt.xlabel("False positive rate"); plt.ylabel("True positive rate")
plt.title(f"Predicting TTC delays of {LONG_MIN}+ minutes (ROC curve)")
plt.legend(); plt.tight_layout()
plt.savefig(OUT / "roc_curve.png", dpi=150)
