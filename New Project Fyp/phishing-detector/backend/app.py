"""
Flask backend for Phishing Detector
"""
import os
import pickle
import json
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from features import extract_features, features_to_list, get_feature_names
import numpy as np

app = Flask(__name__)
CORS(app)

# Load model
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'models', 'phishing_model.pkl')
model = None

def load_model():
    """Load the trained model"""
    global model
    try:
        if os.path.exists(MODEL_PATH):
            with open(MODEL_PATH, 'rb') as f:
                model = pickle.load(f)
            print("Model loaded successfully")
        else:
            print("Warning: Model file not found. Running in demo mode.")
    except Exception as e:
        print(f"Error loading model: {e}")


@app.route('/')
def index():
    """Render main page"""
    return render_template('index.html')


@app.route('/api/analyze', methods=['POST'])
def analyze():
    """
    Analyze a URL for phishing risk
    
    Request JSON:
    {
        "url": "https://example.com"
    }
    
    Response JSON:
    {
        "url": "https://example.com",
        "is_phishing": false,
        "confidence": 0.95,
        "risk_level": "Low",
        "features": {...},
        "recommendations": [...]
    }
    """
    try:
        data = request.get_json()
        url = data.get('url', '').strip()
        
        if not url:
            return jsonify({'error': 'URL is required'}), 400
        
        # Validate URL format
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        # Extract features
        features = extract_features(url)
        features_list = features_to_list(features)
        
        # Make prediction
        if model is not None:
            prediction = model.predict([features_list])[0]
            probabilities = model.predict_proba([features_list])[0]
            confidence = float(max(probabilities))
            is_phishing = bool(prediction)
        else:
            # Demo mode: use simple heuristics
            is_phishing = _demo_prediction(features)
            confidence = 0.5
            prediction = 1 if is_phishing else 0
        
        # Determine risk level
        if is_phishing:
            if confidence > 0.9:
                risk_level = "Critical"
            elif confidence > 0.7:
                risk_level = "High"
            else:
                risk_level = "Medium"
        else:
            if confidence > 0.9:
                risk_level = "Low"
            elif confidence > 0.7:
                risk_level = "Medium"
            else:
                risk_level = "Low-Medium"
        
        # Generate recommendations
        recommendations = _get_recommendations(features, is_phishing)
        
        response = {
            'url': url,
            'is_phishing': is_phishing,
            'confidence': round(confidence, 3),
            'risk_level': risk_level,
            'features': features,
            'recommendations': recommendations,
            'model_type': 'Random Forest' if model else 'Demo (Heuristics)'
        }
        
        return jsonify(response)
    
    except Exception as e:
        print(f"Error in /api/analyze: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/batch-analyze', methods=['POST'])
def batch_analyze():
    """
    Analyze multiple URLs at once
    
    Request JSON:
    {
        "urls": ["url1", "url2", ...]
    }
    """
    try:
        data = request.get_json()
        urls = data.get('urls', [])
        
        if not urls or not isinstance(urls, list):
            return jsonify({'error': 'URLs array is required'}), 400
        
        results = []
        for url in urls[:100]:  # Limit to 100 URLs
            try:
                features = extract_features(url)
                features_list = features_to_list(features)
                
                if model is not None:
                    prediction = model.predict([features_list])[0]
                    confidence = float(max(model.predict_proba([features_list])[0]))
                    is_phishing = bool(prediction)
                else:
                    is_phishing = _demo_prediction(features)
                    confidence = 0.5
                
                results.append({
                    'url': url,
                    'is_phishing': is_phishing,
                    'confidence': round(confidence, 3)
                })
            except Exception as e:
                results.append({
                    'url': url,
                    'error': str(e)
                })
        
        return jsonify({'results': results})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/model-info', methods=['GET'])
def model_info():
    """Get information about the model"""
    if model is not None:
        return jsonify({
            'status': 'loaded',
            'model_type': 'Random Forest',
            'n_estimators': model.n_estimators,
            'max_depth': model.max_depth,
            'feature_count': len(get_feature_names()),
            'features': get_feature_names()
        })
    else:
        return jsonify({
            'status': 'not_loaded',
            'note': 'Running in demo mode with heuristics',
            'features': get_feature_names()
        })


def _demo_prediction(features):
    """Simple heuristic-based prediction for demo mode"""
    score = 0
    
    # Suspicious indicators
    if features['has_at_symbol']:
        score += 3
    if features['double_slash_in_path']:
        score += 3
    if features['has_ip_address']:
        score += 2
    if features['num_dots_in_domain'] > 3:
        score += 1
    if features['num_hyphens_in_domain'] > 1:
        score += 1
    if not features['is_https']:
        score += 1
    if features['is_shortener']:
        score += 2
    if features['has_unusual_tld']:
        score += 1
    if features['url_length'] > 100:
        score += 1
    
    # Positive indicators
    if features['is_https']:
        score -= 1
    if features['num_subdomains'] <= 2:
        score -= 1
    
    return score >= 4


def _get_recommendations(features, is_phishing):
    """Generate recommendations based on features"""
    recommendations = []
    
    if features['has_ip_address']:
        recommendations.append("⚠️ URL uses IP address instead of domain name")
    
    if features['has_at_symbol']:
        recommendations.append("⚠️ URL contains '@' symbol - may hide true domain")
    
    if features['double_slash_in_path']:
        recommendations.append("⚠️ Suspicious URL structure with multiple '//'")
    
    if features['has_port']:
        recommendations.append("⚠️ Custom port specified in URL")
    
    if not features['is_https']:
        recommendations.append("⚠️ URL uses HTTP instead of HTTPS (no encryption)")
    
    if features['is_shortener']:
        recommendations.append("ℹ️ URL uses a shortener service - expand to see real destination")
    
    if features['has_unusual_tld']:
        recommendations.append("ℹ️ URL uses unusual or uncommon TLD")
    
    if features['url_length'] > 100:
        recommendations.append("ℹ️ URL is unusually long")
    
    if is_phishing:
        recommendations.append("🛑 This URL appears to be phishing - do not click or enter credentials")
    else:
        recommendations.append("✅ This URL appears to be legitimate, but always verify")
    
    return recommendations


@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(500)
def server_error(error):
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    load_model()
    app.run(debug=True, host='0.0.0.0', port=5000)
