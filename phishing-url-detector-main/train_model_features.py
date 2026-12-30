import pandas as pd
import pickle
import re
import tldextract
import socket

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier


# =========================
# FEATURE EXTRACTION
# =========================
def extract_features(url):

    features = []

    features.append(len(url))
    features.append(url.count('.'))
    features.append(url.count('-'))
    features.append(url.count('@'))
    features.append(sum(c.isdigit() for c in url))
    features.append(1 if url.startswith("https") else 0)

    keywords = ["login","verify","secure","update","bank","account"]
    features.append(1 if any(word in url.lower() for word in keywords) else 0)

    features.append(1 if re.search(r'\d+\.\d+\.\d+\.\d+', url) else 0)

    ext = tldextract.extract(url)
    domain = ext.domain
    features.append(len(domain))

    try:
        socket.gethostbyname(domain + "." + ext.suffix)
        features.append(1)
    except:
        features.append(0)

    return features


# =========================
# LOAD DATASET
# =========================
data = pd.read_csv("final_dataset.csv")

X = data["URL"]
y = data["Label"]

# Convert URLs to features
X_features = X.apply(extract_features).tolist()

# =========================
# TRAIN TEST SPLIT
# =========================
X_train, X_test, y_train, y_test = train_test_split(
    X_features, y, test_size=0.2, random_state=42
)

# =========================
# TRAIN MODEL
# =========================
model = RandomForestClassifier()
model.fit(X_train, y_train)

# =========================
# ACCURACY
# =========================
accuracy = model.score(X_test, y_test)
print(f"✅ Accuracy: {accuracy * 100:.2f}%")

# =========================
# SAVE MODEL
# =========================
pickle.dump(model, open("model.pkl", "wb"))

print("✅ Feature-based model saved!")