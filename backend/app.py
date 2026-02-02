import os
import re
from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv

# Optional HF AI
try:
    from transformers import pipeline
except ImportError:
    pipeline = None

# Load .env
load_dotenv()
HF_API_KEY = os.getenv("HF_API_KEY")

# Flask setup
app = Flask(__name__, template_folder="templates", static_folder="static")

# --------------------------
# Fallback translator
# --------------------------
def translate_to_dev_format_fallback(text):
    # Split sentences and return first 5 tasks (demo-safe)
    sentences = [s.strip() for s in re.split(r'[.!?]', text) if s.strip()]
    tasks = [{"id": i+1, "task": sentences[i]} for i in range(min(5, len(sentences)))]
    return tasks

# --------------------------
# HF AI translator (optional)
# --------------------------
def translate_to_dev_format_hf(text):
    if pipeline is None:
        return translate_to_dev_format_fallback(text)
    try:
        generator = pipeline(
            "text-generation",
            model="google/flan-t5-small",
            tokenizer="google/flan-t5-small",
            device=-1  # CPU
        )
        prompt = f"""
Convert the following business requirement into 5 numbered developer-friendly tasks.
Output must be numbered 1 to 5, one task per line:

{text}
"""
        result = generator(prompt, max_new_tokens=256, do_sample=False)
        ai_text = result[0]['generated_text'].strip()
        # Extract numbered tasks
        matches = re.findall(r'\d+\.\s*(.+)', ai_text)
        if len(matches) < 1:
            return translate_to_dev_format_fallback(text)
        return [{"id": i+1, "task": t.strip()} for i, t in enumerate(matches[:5])]
    except Exception:
        return translate_to_dev_format_fallback(text)

# --------------------------
# Routes
# --------------------------
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/translate", methods=["POST"])
def translate():
    data = request.get_json()
    text = data.get("text", "").strip()
    if not text:
        return jsonify({"error": "No text provided"}), 400

    # Fallback-first approach: guarantees demo works
    tasks = translate_to_dev_format_hf(text)
    return jsonify({"translated_tasks": tasks})

# --------------------------
if __name__ == "__main__":
    app.run(debug=True)
