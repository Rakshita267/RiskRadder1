
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

# Load dataset
data = pd.read_csv("dataset.csv")

# Check required columns
if "clause" not in data.columns or "category" not in data.columns:
    raise ValueError(
        "dataset.csv must contain clause and category columns."
    )

# Remove missing and empty values
data = data.dropna(subset=["clause", "category"])

data["clause"] = data["clause"].astype(str).str.strip()
data["category"] = data["category"].astype(str).str.strip()

data = data[
    (data["clause"] != "") &
    (data["category"] != "")
]

if data.empty:
    raise ValueError("No valid training data found.")

# Training data
X = data["clause"]
y = data["category"]

print("\nAvailable Risk Categories:")
print(y.value_counts())

# Create machine learning model
model = Pipeline([
    ("tfidf", TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2)
    )),
    ("classifier", LogisticRegression(
        max_iter=1000,
        class_weight="balanced"
    ))
])

# Train using all available data
model.fit(X, y)

print("\nRiskRadder Machine Learning Model Trained Successfully!")
print("\nTotal Training Clauses:", len(X))
print("Total Risk Categories:", y.nunique())

print("\nModel Categories:")
for category in model.classes_:
    print("-", category)
