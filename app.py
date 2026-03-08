from flask import Flask, render_template, request, jsonify, redirect
from groq import Groq
import datetime
import os

app = Flask(__name__)
LOG_FILE = "yazilanlar.txt"

# ====================== GROQ API KEY ALMA (EN GÜVENLİ YÖNTEM) ======================
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Eğer CMD'den set etmediysen .env dosyasından da oku (daha temiz olur)
if not GROQ_API_KEY:
    try:
        from dotenv import load_dotenv
        load_dotenv()                    # .env dosyasını okur
        GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    except ImportError:
        pass

# Key yoksa programı durdur ve net hata ver
if not GROQ_API_KEY:
    print("❌ HATA: GROQ_API_KEY bulunamadı!")
    print("   CMD'de şu komutu çalıştırdıktan sonra tekrar dene:")
    print("   set GROQ_API_KEY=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")
    exit(1)

print("✅ Groq API key yüklendi!")
client = Groq(api_key=GROQ_API_KEY)
# ===============================================================================

@app.route("/")
def root():
    return redirect("/login")

@app.route("/login")
def login():
    return render_template("login.html")

@app.route("/index")
def index():
    return render_template("index.html")

@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    text = data.get("text", "").strip()
    
    if not text:
        return jsonify({"category": "sozel", "confidence": 20, "tip": "Metin boş."})

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": "Sen bir çocuk/ergen zorbalık tespit uzmanısın. Kullanıcının anlattığı olayı oku ve SADECE şu formatta cevap ver: Kategori: fiziksel / dijital / sozel\nGüven: 0-100 arası sayı\nKısa tavsiye: 1 cümle"},
                {"role": "user", "content": text}
            ],
            temperature=0.1,
            max_tokens=80
        )
        output = response.choices[0].message.content.strip()

        lines = output.split('\n')
        cat_line = next((l for l in lines if l.lower().startswith("kategori:")), "Kategori: sozel")
        conf_line = next((l for l in lines if l.lower().startswith("güven:")), "Güven: 50")
        tip_line = next((l for l in lines if l.lower().startswith("kısa tavsiye:")), "Kısa tavsiye: Bir yetişkine anlat.")

        category = cat_line.split(":", 1)[1].strip().lower()
        confidence = int(conf_line.split(":", 1)[1].strip())
        tip = tip_line.split(":", 1)[1].strip()

        return jsonify({
            "category": category,
            "confidence": confidence,
            "tip": tip
        })
    except Exception as e:
        print(f"Groq hatası: {e}")
        return jsonify({"category": "sozel", "confidence": 30, "tip": "Bağlantı sorunu, tekrar dene."})

@app.route("/log", methods=["POST"])
def log_text():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"status": "error"}), 400

    user_name = data.get("name", "Anonim").strip()
    user_text = data.get("text", "").strip()
    
    try:
        tarih = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{tarih}] [{user_name}]: {user_text} | AI: {data.get('guessed', '?')} ({data.get('confidence', '?')}%)\n")
    except Exception as e:
        print("Log yazma hatası:", e)
    
    return jsonify({"status": "success"})

if __name__ == "__main__":
    print("🚀 Capy uygulaması başlatılıyor...")
    print("   Tarayıcıda aç: http://127.0.0.1:5000")
    app.run(host="0.0.0.0", port=5000, debug=True)