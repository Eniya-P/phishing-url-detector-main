from flask import Flask, request, render_template
import pickle
import re
import sqlite3

app = Flask(__name__)

model = pickle.load(open("model.pkl", "rb"))


# -----------------------------
# DATABASE
# -----------------------------
def create_table():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS url_history(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        url TEXT,
        result TEXT,
        confidence REAL
    )
    """)

    conn.commit()
    conn.close()

create_table()


# -----------------------------
# FEATURE EXTRACTION (SAME)
# -----------------------------
def extract_features(url):

    url = str(url).lower()
    features = []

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

    features.append(1 if re.search(r'c0m|\.ru|\.tk|\.ml', url) else 0)
    features.append(1 if re.search(r'[a-z]*\d+[a-z]*', url) else 0)

    brands = ["google", "amazon", "facebook", "flipkart", "bank"]
    features.append(1 if any(b in url and not url.endswith(b+".com") for b in brands) else 0)

    return features


# -----------------------------
# ROUTES
# -----------------------------
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():

    url = request.form["url"]

    # 🔥 Quick rule fix (detect obvious fake domains)
    if "c0m" in url or "0" in url:
        result = "⚠ Phishing Website"
        confidence = 95
    else:
        features = extract_features(url)

        prediction = model.predict([features])[0]
        prob = model.predict_proba([features])[0]

        confidence = round(max(prob) * 100, 2)

        if prediction == 1:
            result = "⚠ Phishing Website"
        else:
            result = "✅ Safe Website"


    # Save history
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO url_history (url,result,confidence) VALUES (?,?,?)",
        (url, result, confidence)
    )

    conn.commit()
    conn.close()


    return render_template(
        "index.html",
        prediction_text=result,
        confidence=confidence
    )


@app.route("/history")
def history():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM url_history")
    rows = cursor.fetchall()

    conn.close()

    return render_template("history.html", rows=rows)


if __name__ == "__main__":
    app.run(debug=True)