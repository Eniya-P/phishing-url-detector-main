import pandas as pd
import random

# =========================
# STEP 1: LOAD PHISHING URLs
# =========================
phish = pd.read_csv("openphish.txt", header=None)
phish.columns = ["URL"]
phish["Label"] = 1   # 1 = Phishing

# =========================
# STEP 2: GENERATE SAFE URLs
# =========================
base_domains = [
    "google.com", "amazon.in", "microsoft.com", "apple.com",
    "github.com", "stackoverflow.com", "linkedin.com",
    "youtube.com", "netflix.com", "flipkart.com",
    "instagram.com", "twitter.com", "paypal.com",
    "adobe.com", "nasa.gov", "bbc.com", "nytimes.com",
    "reddit.com", "quora.com"
]

paths = ["", "/home", "/about", "/login", "/products", "/services"]

safe_urls = []

for i in range(500):
    domain = random.choice(base_domains)
    path = random.choice(paths)
    safe_urls.append(f"https://www.{domain}{path}")

safe = pd.DataFrame(safe_urls, columns=["URL"])
safe["Label"] = 0   # 0 = Safe

# =========================
# STEP 3: COMBINE DATA
# =========================
data = pd.concat([phish, safe])

# Shuffle dataset
data = data.sample(frac=1).reset_index(drop=True)

# =========================
# STEP 4: SAVE DATASET
# =========================
data.to_csv("final_dataset.csv", index=False)

print("✅ Dataset created successfully!")
print(f"Total URLs: {len(data)}")
print(f"Phishing: {len(phish)}")
print(f"Safe: {len(safe)}")