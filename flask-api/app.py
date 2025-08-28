from flask import Flask, request, jsonify
from transformers import pipeline
from langdetect import detect, LangDetectException
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

print("Загрузка моделей")
en_model = pipeline("sentiment-analysis", model="distilbert-base-uncased-finetuned-sst-2-english")
ru_model = pipeline("sentiment-analysis", model="blanchefort/rubert-base-cased-sentiment")
print("Модели загружены.")

def analyze_text(text):
    stripped_text = text.strip()
    if not stripped_text:
        return {
            "sentiment": "empty",
            "color": "#ffffff",
            "text_color": "#000000",
            "score": 0.0
        }
    words = [word for word in stripped_text.split() if word.strip()]
    if len(words) < 3:
        return {
            "sentiment": "short",
            "color": "#eeeeee",
            "text_color": "#000000",
            "score": 0.0
        }
    try:
        lang = detect(stripped_text)
    except LangDetectException:
        return {
            "sentiment": "unknown",
            "color": "#ffffff",
            "text_color": "#000000",
            "score": 0.0
        }

    if lang not in ['ru', 'en']:
        return {
            "sentiment": "unsupported",
            "color": "#ffffff",
            "text_color": "#000000",
            "score": 0.0
        }

    try:
        if lang == 'ru':
            result = ru_model(text)[0]
            label_map = {
                'POSITIVE': ('positive', '#d4edda', '#155724'),
                'NEGATIVE': ('negative', '#f8d7da', '#721c24'),
                'NEUTRAL': ('neutral', '#e0e0e0', '#383d41')
            }
        else:  # en
            result = en_model(text)[0]
            label_map = {
                'POSITIVE': ('positive', '#d4edda', '#155724'),
                'NEGATIVE': ('negative', '#f8d7da', '#721c24'),
                'NEUTRAL': ('neutral', '#e0e0e0', '#383d41')
            }

        label = result['label'].upper()
        sentiment, color, text_color = label_map.get(label, ('neutral', '#e0e0e0', '#383d41'))
        
        return {
            "sentiment": sentiment,
            "score": round(result['score'], 3),
            "color": color,
            "text_color": text_color
        }

    except Exception as e:
        return {
            "sentiment": "error",
            "color": "#fff3cd",
            "text_color": "#856404",
            "score": 0.0,
            "error": str(e)
        }

@app.route('/analyze', methods=['POST', 'OPTIONS'])
def analyze_single():
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'}), 200
    
    data = request.get_json()
    text = data.get('text', '')
    if not text:
        return jsonify({'error': 'Text is required'}), 400
    
    result = analyze_text(text)
    return jsonify(result)

@app.route('/analyze_batch', methods=['POST', 'OPTIONS'])
def analyze_batch():
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'}), 200
    
    data = request.get_json()
    texts = data.get('texts', [])
    if not isinstance(texts, list):
        return jsonify({'error': 'Texts must be an array'}), 400
    
    results = [analyze_text(text) for text in texts]
    return jsonify(results)

@app.route('/health')
def health_check():
    return 'OK'  
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
