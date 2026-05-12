import os
import json
from flask import Flask, request, jsonify, render_template_string, redirect, url_for, session
from flask import send_from_directory
from werkzeug.utils import secure_filename
from datetime import datetime
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

ADMIN_PASSWORD = "teacher123"

ANSWERS_FILE = "answers.json"
if not os.path.exists(ANSWERS_FILE):
    with open(ANSWERS_FILE, "w") as f:
        json.dump([], f)

def save_answer(data):
    with open(ANSWERS_FILE, "r") as f:
        answers = json.load(f)
    answers.append(data)
    with open(ANSWERS_FILE, "w") as f:
        json.dump(answers, f, indent=2)

def get_answers():
    with open(ANSWERS_FILE, "r") as f:
        return json.load(f)

# --------------------------------------------------------------
# HTML-шаблон ученика (светлый кибер-дизайн, 6 слов vocab, 1 текст grammar)
# --------------------------------------------------------------
STUDENT_PAGE = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>Techquest · кибер-платформа</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0-beta3/css/all.min.css">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            background: linear-gradient(135deg, #0e1c2f 0%, #1a2a3f 100%);
            font-family: 'Inter', 'Segoe UI', system-ui, sans-serif;
            color: #eef2ff;
            padding: 2rem 1.5rem;
        }

        .container {
            max-width: 1300px;
            margin: 0 auto;
        }

        /* неоновый заголовок */
        .header h1 {
            font-size: 2.2rem;
            text-align: center;
            background: linear-gradient(135deg, #a5f0ff, #5dade2);
            -webkit-background-clip: text;
            background-clip: text;
            color: transparent;
            text-shadow: 0 0 8px rgba(93, 173, 226, 0.3);
            margin-bottom: 1rem;
        }

        .student-info {
            background: rgba(20, 35, 55, 0.8);
            backdrop-filter: blur(10px);
            border-radius: 2rem;
            padding: 0.8rem 1.5rem;
            margin-bottom: 2rem;
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: center;
            gap: 1rem;
            border: 1px solid #3b82f680;
            box-shadow: 0 5px 15px rgba(0,0,0,0.2);
        }

        .student-info input {
            background: #0f172a;
            border: 1px solid #5dade2;
            border-radius: 2rem;
            padding: 0.5rem 1rem;
            color: white;
            width: 250px;
            outline: none;
        }

        button {
            background: linear-gradient(95deg, #3b82f6, #5dade2);
            border: none;
            border-radius: 2rem;
            padding: 0.5rem 1.2rem;
            color: white;
            font-weight: 600;
            cursor: pointer;
            transition: 0.2s;
            box-shadow: 0 2px 6px rgba(0,0,0,0.3);
        }

        button:hover {
            transform: scale(1.02);
            filter: brightness(1.05);
        }

        .segments {
            display: flex;
            gap: 1.8rem;
            justify-content: center;
            margin-bottom: 2.5rem;
            flex-wrap: wrap;
        }

        .segment-card {
            background: #14273ecc;
            backdrop-filter: blur(8px);
            border-radius: 1.8rem;
            padding: 1.5rem 2rem;
            width: 260px;
            text-align: center;
            cursor: pointer;
            border: 1px solid #5dade2;
            transition: 0.2s;
            box-shadow: 0 8px 20px rgba(0,0,0,0.2);
        }

        .segment-card.active {
            border-color: #facc15;
            background: #1e3a5fcc;
            transform: translateY(-3px);
            box-shadow: 0 0 12px #facc1566;
        }

        .segment-card i {
            font-size: 2.8rem;
            color: #5dade2;
            margin-bottom: 0.6rem;
        }

        .segment-card h2 { font-size: 1.6rem; font-weight: 500; margin: 0.5rem 0; }
        .segment-card p { color: #b9d0f0; font-size: 0.85rem; }

        .content-panel {
            background: #102231cc;
            backdrop-filter: blur(10px);
            border-radius: 2rem;
            border: 1px solid #5dade2;
            padding: 1.8rem;
            margin-top: 1rem;
            display: none;
        }
        .content-panel.active-panel { display: block; }

        .section-title {
            font-size: 1.5rem;
            font-weight: 600;
            border-left: 4px solid #facc15;
            padding-left: 1rem;
            margin-bottom: 1.5rem;
        }

        .vocab-grid, .grammar-area {
            display: flex;
            flex-direction: column;
            gap: 1.2rem;
        }

        .vocab-item {
            background: #0f1a28;
            border-radius: 1.2rem;
            padding: 1rem;
            border-left: 4px solid #5dade2;
        }

        .vocab-def {
            font-weight: 500;
            margin-bottom: 0.5rem;
        }

        .vocab-input {
            width: 100%;
            background: #0a101f;
            border: 1px solid #3b82f6;
            border-radius: 2rem;
            padding: 0.5rem 1rem;
            color: white;
        }

        .task-card {
            background: #0f1a28;
            border-radius: 1.2rem;
            padding: 1.2rem;
            border: 1px solid #2d4a6e;
        }

        textarea {
            width: 100%;
            background: #0a101f;
            border: 1px solid #3b82f6;
            border-radius: 1rem;
            padding: 0.7rem;
            color: white;
            margin: 0.5rem 0;
            resize: vertical;
        }

        .record-controls {
            display: flex;
            gap: 1rem;
            justify-content: center;
            margin: 1rem 0;
        }

        .random-app-name {
            font-size: 1.8rem;
            background: #1e3a5f;
            display: inline-block;
            padding: 0.2rem 1.2rem;
            border-radius: 3rem;
            margin: 0.8rem 0;
            color: #facc15;
        }

        .submit-btn {
            background: #10b981;
            margin-top: 1.5rem;
            width: 100%;
            padding: 0.7rem;
            font-size: 1rem;
        }

        .badge {
            font-size: 0.7rem;
            background: #1f3a5f;
            padding: 0.2rem 0.8rem;
            border-radius: 2rem;
            display: inline-block;
        }
    </style>
</head>
<body>
<div class="container">
    <div class="header"><h1>⚡ TECHQUEST ⚡</h1></div>
    <div class="student-info">
        <label><i class="fas fa-user-astronaut"></i> Your name:</label>
        <input type="text" id="studentName" placeholder="e.g. Aidar Sapar">
    </div>
    <div class="segments">
        <div class="segment-card" data-panel="vocabPanel"><i class="fas fa-book-open"></i><h2>Vocabulary</h2><p>6 tech terms</p></div>
        <div class="segment-card" data-panel="grammarPanel"><i class="fas fa-code"></i><h2>Grammar</h2><p>reported speech</p></div>
        <div class="segment-card" data-panel="speakingPanel"><i class="fas fa-microphone-alt"></i><h2>Speaking</h2><p>app review</p></div>
    </div>

    <!-- VOCABULARY PANEL (6 слов) -->
    <div id="vocabPanel" class="content-panel">
        <div class="section-title"><i class="fas fa-graduation-cap"></i> Match definitions</div>
        <div class="vocab-grid" id="vocabList"></div>
        <button id="submitVocabBtn" class="submit-btn">📤 Submit Vocabulary to teacher</button>
    </div>

    <!-- GRAMMAR PANEL (один текст → reported speech) -->
    <div id="grammarPanel" class="content-panel">
        <div class="section-title"><i class="fas fa-terminal"></i> Grammar · Reported speech</div>
        <div class="task-card">
            <p><strong>📖 Convert the dialogue into reported speech:</strong></p>
            <div style="background:#0f172a; padding:0.8rem; border-radius:1rem; margin:1rem 0;">
                <em>Tom: "I can't find the app."</em><br>
                <em>Anna: "Does this app work offline?"</em><br>
                <em>Tom: "I will check the settings tomorrow."</em>
            </div>
            <textarea id="grammarAnswer" rows="5" placeholder="Write your reported speech version here..."></textarea>
            <button id="submitGrammarBtn" class="submit-btn">📤 Submit Grammar to teacher</button>
        </div>
    </div>

    <!-- SPEAKING PANEL (без изменений) -->
    <div id="speakingPanel" class="content-panel">
        <div class="section-title"><i class="fas fa-headset"></i> Voice review</div>
        <div class="task-card">
            <p>Your random app: <span class="random-app-name" id="randomAppName"></span></p>
            <div class="record-controls">
                <button id="startRecordBtn">🎙️ Start recording</button>
                <button id="stopRecordBtn" disabled>⏹️ Stop</button>
                <button id="playRecordBtn" disabled>🔊 Play</button>
            </div>
            <audio id="audioPlayback" controls style="display:none;"></audio>
            <div id="speakingFeedback" class="feedback"></div>
            <button id="submitSpeakingBtn" class="submit-btn">📤 Submit Speaking to teacher</button>
        </div>
    </div>
</div>

<script>
    // ---------- VOCABULARY (6 слов) ----------
    const vocabItems = [
        { word: "tech savvy", definition: "Skilled in using digital technology." },
        { word: "digital native", definition: "Born during the age of digital technology." },
        { word: "algorithm", definition: "Set of rules for problem-solving." },
        { word: "spreadsheet", definition: "Electronic document with rows and columns." },
        { word: "adblocker", definition: "Software that blocks ads." },
        { word: "cloud library", definition: "Remote digital storage service." }
    ];

    const vocabContainer = document.getElementById("vocabList");
    const vocabInputs = [];

    function renderVocab() {
        vocabContainer.innerHTML = "";
        vocabItems.forEach((item, idx) => {
            const div = document.createElement("div");
            div.className = "vocab-item";
            div.innerHTML = `
                <div class="vocab-def">📌 ${item.definition}</div>
                <input type="text" class="vocab-input" data-idx="${idx}" placeholder="Your answer...">
            `;
            vocabContainer.appendChild(div);
            const input = div.querySelector("input");
            vocabInputs.push(input);
        });
    }
    renderVocab();

    // ---------- GRAMMAR ----------
    const grammarAnswer = document.getElementById("grammarAnswer");

    // ---------- SPEAKING (запись) ----------
    let mediaRecorder, audioChunks, audioBlob = null;
    const startBtn = document.getElementById("startRecordBtn");
    const stopBtn = document.getElementById("stopRecordBtn");
    const playBtn = document.getElementById("playRecordBtn");
    const audioPlay = document.getElementById("audioPlayback");
    const speakFeed = document.getElementById("speakingFeedback");

    startBtn.onclick = async () => {
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            mediaRecorder = new MediaRecorder(stream);
            audioChunks = [];
            mediaRecorder.ondataavailable = e => audioChunks.push(e.data);
            mediaRecorder.onstop = () => {
                audioBlob = new Blob(audioChunks, { type: "audio/webm" });
                const url = URL.createObjectURL(audioBlob);
                audioPlay.src = url;
                audioPlay.style.display = "block";
                playBtn.disabled = false;
                speakFeed.innerHTML = "✅ Recording ready.";
                stream.getTracks().forEach(t=>t.stop());
            };
            mediaRecorder.start();
            startBtn.disabled = true;
            stopBtn.disabled = false;
            playBtn.disabled = true;
            speakFeed.innerHTML = "🔴 Recording...";
        } catch(e) {
            speakFeed.innerHTML = "❌ Microphone access needed.";
        }
    };
    stopBtn.onclick = () => { if(mediaRecorder && mediaRecorder.state !== "inactive") { mediaRecorder.stop(); startBtn.disabled = false; stopBtn.disabled = true; } };
    playBtn.onclick = () => { if(audioPlay.src) audioPlay.play(); };

    const apps = ["Kaspi.kz","Wildberries","Yandex Go","Halyk Bank","2GIS"];
    document.getElementById("randomAppName").innerText = apps[Math.floor(Math.random()*apps.length)];

    // ----- Отправка данных -----
    const studentNameInput = document.getElementById("studentName");

    async function sendData(segment, formData) {
        const name = studentNameInput.value.trim();
        if(!name) { alert("Enter your name first"); return false; }
        formData.append("student_name", name);
        formData.append("segment", segment);
        const response = await fetch("/submit", { method: "POST", body: formData });
        if(response.ok) {
            alert(`${segment} answers submitted!`);
            return true;
        } else {
            alert("Error. Try again.");
            return false;
        }
    }

    // Vocabulary submit
    document.getElementById("submitVocabBtn").onclick = async () => {
        const formData = new FormData();
        for(let i=0; i<vocabItems.length; i++) {
            formData.append(`vocab_word_${i}`, vocabItems[i].word);
            formData.append(`vocab_answer_${i}`, vocabInputs[i].value.trim());
        }
        await sendData("vocabulary", formData);
    };

    // Grammar submit
    document.getElementById("submitGrammarBtn").onclick = async () => {
        const formData = new FormData();
        formData.append("grammar_answer", grammarAnswer.value.trim());
        await sendData("grammar", formData);
    };

    // Speaking submit
    document.getElementById("submitSpeakingBtn").onclick = async () => {
        if(!audioBlob) { alert("Please record your voice first."); return; }
        const formData = new FormData();
        formData.append("speaking_app", document.getElementById("randomAppName").innerText);
        formData.append("audio", audioBlob, `${studentNameInput.value.trim()}_speaking.webm`);
        await sendData("speaking", formData);
    };

    // ---------- PANEL SWITCH ----------
    const panels = {
        vocabPanel: document.getElementById("vocabPanel"),
        grammarPanel: document.getElementById("grammarPanel"),
        speakingPanel: document.getElementById("speakingPanel")
    };
    document.querySelectorAll(".segment-card").forEach(card => {
        card.addEventListener("click", () => {
            Object.keys(panels).forEach(pid => panels[pid].classList.remove("active-panel"));
            panels[card.dataset.panel].classList.add("active-panel");
            document.querySelectorAll(".segment-card").forEach(c => c.classList.remove("active"));
            card.classList.add("active");
        });
    });
    document.querySelector(".segment-card[data-panel='vocabPanel']").click();
</script>
</body>
</html>
"""

# --------------------------------------------------------------
# Админ-панель (обновлена под новую структуру)
# --------------------------------------------------------------
ADMIN_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Techquest Admin</title>
    <style>
        body { font-family: system-ui; background: #0e1c2f; color: #eee; padding: 2rem; }
        table { border-collapse: collapse; width: 100%; background: #14273e; border-radius: 1rem; overflow: auto; display: block; }
        th, td { border: 1px solid #2d4a6e; padding: 0.8rem; text-align: left; vertical-align: top; }
        th { background: #1e3a5f; }
        .segment-badge { display: inline-block; padding: 0.2rem 0.6rem; border-radius: 1rem; font-size: 0.7rem; font-weight: bold; }
        .segment-vocab { background: #3b82f6; }
        .segment-grammar { background: #8b5cf6; }
        .segment-speaking { background: #10b981; }
    </style>
</head>
<body>
    <h1>📋 Student Answers</h1>
    <p><a href="/admin/logout">Logout</a></p>
    <div style="overflow-x: auto;">
    <table>
        <tr><th>Time</th><th>Student</th><th>Segment</th><th>Details</th><th>Audio</th></tr>
        {% for a in answers %}
        <tr>
            <td>{{ a.timestamp[:19] }}</td>
            <td>{{ a.student_name }}</td>
            <td><span class="segment-badge segment-{{ a.segment }}">{{ a.segment }}</span></td>
            <td>
                {% if a.segment == 'vocabulary' %}
                    <strong>Vocabulary answers:</strong><br>
                    {% for i in range(6) %}
                        {{ a.get('vocab_word_' ~ i, '') }} → {{ a.get('vocab_answer_' ~ i, '') }}<br>
                    {% endfor %}
                {% elif a.segment == 'grammar' %}
                    <strong>Reported speech:</strong> {{ a.grammar_answer }}
                {% elif a.segment == 'speaking' %}
                    <strong>App:</strong> {{ a.speaking_app }}
                {% endif %}
            </td>
            <td>{% if a.audio_file %}<a href="/uploads/{{ a.audio_file }}" target="_blank">Play/Download</a>{% else %}—{% endif %}</td>
        </tr>
        {% endfor %}
    </table>
    </div>
</body>
</html>
"""

# --------------------------------------------------------------
# Flask routes
# --------------------------------------------------------------
@app.route("/")
def student():
    return render_template_string(STUDENT_PAGE)

@app.route("/submit", methods=["POST"])
def submit():
    segment = request.form.get("segment", "unknown")
    data = {
        "timestamp": datetime.now().isoformat(),
        "student_name": request.form.get("student_name", ""),
        "segment": segment,
        "audio_file": None
    }
    if segment == "vocabulary":
        for i in range(6):
            data[f"vocab_word_{i}"] = request.form.get(f"vocab_word_{i}", "")
            data[f"vocab_answer_{i}"] = request.form.get(f"vocab_answer_{i}", "")
    elif segment == "grammar":
        data["grammar_answer"] = request.form.get("grammar_answer", "")
    elif segment == "speaking":
        data["speaking_app"] = request.form.get("speaking_app", "")
        if "audio" in request.files:
            file = request.files["audio"]
            if file.filename:
                filename = secure_filename(f"{data['student_name']}_{datetime.now().timestamp()}.webm")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                data["audio_file"] = filename
    save_answer(data)
    return jsonify({"status": "ok"}), 200

@app.route("/admin", methods=["GET", "POST"])
def admin():
    if request.method == "POST":
        if request.form.get("password") == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect(url_for("admin_dashboard"))
        else:
            return "Wrong password", 403
    if session.get("admin"):
        return redirect(url_for("admin_dashboard"))
    return '''
        <form method="post">
            <input type="password" name="password" placeholder="Password" required>
            <button type="submit">Login</button>
        </form>
    '''

@app.route("/admin/dashboard")
def admin_dashboard():
    if not session.get("admin"):
        return redirect(url_for("admin"))
    answers = get_answers()
    return render_template_string(ADMIN_TEMPLATE, answers=answers[::-1])

@app.route("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    return redirect(url_for("admin"))

@app.route("/uploads/<filename>")
def uploaded_file(filename):
    if not session.get("admin"):
        return "Unauthorized", 401
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)