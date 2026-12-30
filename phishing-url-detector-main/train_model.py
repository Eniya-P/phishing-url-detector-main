import pandas as pd
import pickle
import re

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier


# -----------------------------
# FEATURE EXTRACTION (UPDATED)
# -----------------------------
def extract_features(url):

    url = str(url).lower()
    features = []

    # Basic features
    features.append(len(url))
    features.append(url.count("."))
    features.append(url.count("-"))
    features.append(url.count("@"))
    features.append(sum(c.isdigit() for c in url))
    features.append(1 if url.startswith("https") else 0)

    keywords = ["login","verify","secure","update","bank","account"]
    features.append(1 if any(word in url for word in keywords) else 0)

    features.append(1 if re.search(r'\d+\.\d+\.\d+\.\d+', url) else 0)
    features.append(url.count("/"))
    features.append(url.count("?"))

    # 🔥 Advanced features
    features.append(1 if re.search(r'c0m|\.ru|\.tk|\.ml', url) else 0)
    features.append(1 if re.search(r'[a-z]*\d+[a-z]*', url) else 0)

    brands = ["google", "amazon", "facebook", "flipkart", "bank"]
    features.append(1 if any(b in url and not url.endswith(b+".com") for b in brands) else 0)

    return features


# -----------------------------
# LOAD DATASET
# -----------------------------
print("📂 Loading dataset...")

data = pd.read_csv("new_data_urls.csv")
data = data.dropna()

if "url" not in data.columns or "status" not in data.columns:
    print("❌ CSV must contain 'url' and 'status'")
    exit()

print("✅ Dataset Loaded")


# -----------------------------
# PREPARE DATA
# -----------------------------
X = []
y = []

print("⚙️ Extracting features...")

for index, row in data.iterrows():
    url = row["url"]
    label = row["status"]

    X.append(extract_features(url))
    y.append(label)

print("✅ Features Ready")


# -----------------------------
# SPLIT
# -----------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)


# -----------------------------
# TRAIN MODEL
# -----------------------------
print("🤖 Training model...")

model = RandomForestClassifier(n_estimators=200, max_depth=15)
model.fit(X_train, y_train)

accuracy = model.score(X_test, y_test)
print("📊 Accuracy:", round(accuracy * 100, 2), "%")


# -----------------------------
# SAVE MODEL
# -----------------------------
pickle.dump(model, open("model.pkl", "wb"))

print("💾 Model Saved!")