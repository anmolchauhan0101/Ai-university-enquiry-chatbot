from flask import Flask, render_template, request, jsonify
import requests
from bs4 import BeautifulSoup
import re
from university_db import UNIVERSITY_DB

app = Flask(__name__)
HEADERS = {"User-Agent": "Mozilla/5.0"}

def clean_text(text):
    if not text: return ""
    text = re.sub(r'\[.*?\]', '', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def fetch_wikipedia_summary(name):
    try:
        q = name.replace(' ', '_')
        url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{q}"
        r = requests.get(url, headers=HEADERS, timeout=8)
        if r.status_code == 200:
            data = r.json()
            if 'extract' in data and data['extract']:
                if "may refer to" in data['extract'].lower():
                    return None
                return clean_text(data['extract'])
    except:
        return None
    return None

def scrape_official_page(url):
    try:
        r = requests.get(url, headers=HEADERS, timeout=8)
        if r.status_code != 200:
            return None
        soup = BeautifulSoup(r.text, 'html.parser')
        paragraphs = soup.find_all('p')
        text = " ".join([p.get_text(" ", strip=True) for p in paragraphs[:30]])
        text = clean_text(text)
        lines = [line for line in text.split('. ') if any(k in line.lower() for k in ('fee', 'tuition', 'course', 'program', 'admission'))]
        return ". ".join(lines[:6])
    except:
        return None
    
def generate_ai_response(query):
    q_lower = query.lower().strip()
    uni_info = None
    for name in UNIVERSITY_DB:
        if name in q_lower:
            uni_info = UNIVERSITY_DB[name]
            break
    response_parts = []

    # 1️⃣ University overview
    wiki_summary = fetch_wikipedia_summary(query)
    if wiki_summary:
        response_parts.append(f"🎓 **Overview:**\n{wiki_summary[:600]}")  # first 600 chars

    # 2️⃣ Official Website
    if uni_info:
        response_parts.append(f"🌐 **Official Website:**\n{uni_info['website']}")

    # 3️⃣ Courses & Programs
    courses_text = None
    if uni_info and 'courses_url' in uni_info:
        courses_text = scrape_official_page(uni_info['courses_url'])
    if courses_text:
        response_parts.append(f"🎓 **Courses & Programs:**\n{courses_text}")
    elif uni_info and 'keywords' in uni_info:
        response_parts.append(f"🎓 **Courses & Programs:**\n{', '.join(uni_info['keywords'])}")

    # 4️⃣ Fees & Admissions
    fees_text = None
    if uni_info and 'courses_url' in uni_info:
        fees_text = scrape_official_page(uni_info['courses_url'])
    if fees_text:
        response_parts.append(f"💰 **Fees & Admissions:**\n{fees_text}")

    # 5️⃣ Suggested follow-ups
    if uni_info:
        response_parts.append("💡 **You can ask about:**\n- Courses\n- Fees\n- Admissions\n- Ranking")

    if not response_parts:
        return "❌ Sorry — could not find detailed information. Try queries like 'DIT University courses' or 'Harvard University ranking'."

    return "\n\n".join(response_parts)

# ----------- Flask routes -----------
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/ask", methods=["POST"])
def ask():
    user_input = request.form.get("question", "")
    answer = generate_ai_response(user_input)
    return jsonify({"answer": answer})

if __name__ == "__main__":
    app.run(debug=True)
