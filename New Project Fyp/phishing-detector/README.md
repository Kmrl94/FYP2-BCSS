# Phishing Detector - Fullstack Application

A machine learning-powered phishing detection system built with Flask, Scikit-learn, and Bootstrap.

## 🎯 Features

- **URL Analysis**: 17-feature extraction from URLs
- **Machine Learning Model**: Random Forest classifier with 100 trees
- **Real-time Detection**: Instant phishing risk assessment
- **Feature Visualization**: Detailed feature breakdown for each URL
- **Confidence Scoring**: Probability-based risk assessment
- **Actionable Recommendations**: Security guidance for users
- **Batch Analysis**: Analyze multiple URLs at once
- **Responsive UI**: Bootstrap-based responsive frontend

## 📋 Technology Stack

| Component | Technology |
|-----------|-----------|
| Backend | Flask 2.3 |
| Machine Learning | Scikit-learn |
| Model | Random Forest |
| Frontend | Bootstrap 5 |
| Frontend Logic | Vanilla JavaScript |

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip or conda

### Installation

1. **Clone/Download the project**
```bash
cd phishing-detector/backend
```

2. **Create virtual environment** (optional but recommended)
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Train the model** (first time only)
```bash
python train_model.py
```

This will:
- Extract features from 20 phishing and 20 legitimate URLs
- Train a Random Forest model with 100 trees
- Save the model to `backend/models/phishing_model.pkl`
- Display accuracy and feature importance

5. **Run the Flask app**
```bash
python app.py
```

The application will be available at: `http://localhost:5000`

## 📊 Feature Engineering

The system extracts 17 features from each URL:

1. **URL Length** - Phishing URLs tend to be longer
2. **@ Symbol** - Used to hide real domain
3. **Double Slash** - Suspicious URL structure
4. **IP Address** - Uses IP instead of domain
5. **Dots in Domain** - Multiple domains in URL
6. **Hyphens in Domain** - Common in phishing
7. **Port Specification** - Custom ports are suspicious
8. **HTTPS Usage** - Legitimate sites use HTTPS
9. **Path Length** - Long paths can be suspicious
10. **Query Parameters** - Number of parameters
11. **Suspicious Characters** - Special characters in URL
12. **URL Shortener** - Hides real destination
13. **Domain Reputation** - External reputation score
14. **Domain Entropy** - Randomness of domain
15. **Domain Label Length** - Average subdomain length
16. **Number of Subdomains** - Multiple subdomains suspicious
17. **Unusual TLD** - Uncommon top-level domains

## 📁 Project Structure

```
phishing-detector/
├── backend/
│   ├── app.py                 # Flask application
│   ├── features.py            # Feature extraction logic
│   ├── train_model.py         # Model training script
│   ├── models/
│   │   └── phishing_model.pkl # Trained model (generated)
│   ├── templates/
│   │   └── index.html         # Frontend HTML
│   └── static/
│       ├── css/
│       │   └── style.css      # Styling
│       └── js/
│           └── app.js         # Frontend logic
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## 🔌 API Endpoints

### POST `/api/analyze`
Analyze a single URL for phishing risk.

**Request:**
```json
{
  "url": "https://example.com"
}
```

**Response:**
```json
{
  "url": "https://example.com",
  "is_phishing": false,
  "confidence": 0.95,
  "risk_level": "Low",
  "features": { ... },
  "recommendations": [ ... ],
  "model_type": "Random Forest"
}
```

### POST `/api/batch-analyze`
Analyze multiple URLs at once.

**Request:**
```json
{
  "urls": ["url1", "url2", "url3"]
}
```

### GET `/api/model-info`
Get information about the model.

**Response:**
```json
{
  "status": "loaded",
  "model_type": "Random Forest",
  "n_estimators": 100,
  "feature_count": 17,
  "features": [ ... ]
}
```

## 🎨 Frontend Interface

The web interface includes:

- **URL Analysis Form**: Enter URLs for scanning
- **Risk Level Indicator**: Visual risk assessment
- **Confidence Score**: Probability-based scoring with progress bar
- **Feature Analysis**: Detailed feature breakdown in accordion
- **Recommendations**: Actionable security advice
- **Quick Tests**: Pre-loaded test URLs
- **Responsive Design**: Works on desktop, tablet, and mobile

## 🤖 Model Performance

The Random Forest model trained on the included dataset:

- Extracts 17 features per URL
- Uses 100 decision trees
- Includes feature importance rankings
- Achieves good accuracy on clean URLs

**Note**: For production use, train on a larger, more comprehensive dataset.

## 🔧 Configuration

### Training Parameters
Edit `train_model.py` to adjust:
- `n_estimators`: Number of trees (default: 100)
- `max_depth`: Maximum tree depth (default: 10)
- `min_samples_split`: Minimum samples to split (default: 5)

### Flask Configuration
Edit `app.py` to adjust:
- `debug`: Enable/disable debug mode
- `host`: Server host (default: 0.0.0.0)
- `port`: Server port (default: 5000)

## 🚀 Deployment

### Using Gunicorn (Production)
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Using Docker
Create a `Dockerfile`:
```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

Build and run:
```bash
docker build -t phishing-detector .
docker run -p 5000:5000 phishing-detector
```

## ⚠️ Important Notes

1. **Educational Purpose**: This tool is designed for educational purposes and security awareness.
2. **Not Perfect**: No ML model is 100% accurate. Always use multiple security layers.
3. **Dataset Size**: The included training data is small. For production, use thousands of URLs.
4. **Regular Updates**: Phishing tactics evolve. Retrain periodically with new data.
5. **Never Share Credentials**: Don't enter passwords or sensitive data in any URL analyzer.

## 📚 Feature Importance

Typical feature importance ranking:
1. HTTPS Protocol
2. IP Address Detection
3. @ Symbol Detection
4. Domain Entropy
5. URL Shortener
6. Domain Dots/Subdomains
7. Suspicious Characters
8. And others...

Run `python train_model.py` to see your specific model's rankings.

## 🛠️ Troubleshooting

### Model not loading
- Check `backend/models/phishing_model.pkl` exists
- Run `python train_model.py` to regenerate
- Check file permissions

### Port already in use
- Change port in `app.py`
- Or kill existing process on port 5000

### Dependency issues
- Use virtual environment: `python -m venv venv`
- Reinstall dependencies: `pip install -r requirements.txt`

## 📖 References

- [Scikit-learn Random Forest](https://scikit-learn.org/stable/modules/ensemble.html#forests)
- [OWASP Phishing Prevention](https://owasp.org/www-community/attacks/phishing)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Bootstrap Documentation](https://getbootstrap.com/docs/)

## 📝 License

This project is open source for educational purposes.

## 👤 Author

FYP Project - Fullstack Phishing Detector

---

**Last Updated**: May 2026
