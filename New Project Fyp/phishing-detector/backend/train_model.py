"""
Train Random Forest model for phishing detection
"""
import pickle
import os
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from features import extract_features, features_to_list, get_feature_names

# Sample URLs for training (in production, use a larger dataset)
PHISHING_URLS = [
    'http://192.168.1.1/admin.php',
    'http://www.paypa1.com/login',
    'https://bit.ly/free-money',
    'http://account-verify-ebay.com',
    'http://secure-amazon-update.net',
    'http://223.165.64.144/login',
    'http://www.facebook-security-check.tk',
    'http://admin@192.168.0.1:8080/panel',
    'http://www.verify-your-account.ru',
    'http://ap01e-amazon.com/signin',
    'http://www.paypa1-security.info',
    'http://update-apple-id-verify.xyz',
    'http://bank-of-america-login.com',
    'http://www.chase-online-security.net',
    'http://verify-google-account-now.tk',
    'http://www.wells-fargo-secure-login.ru',
    'http://office365-login-verification.com',
    'http://www.microsoft-account-secure.net',
    'http://dropbox-files-verify.com',
    'http://confirm-steam-account.ru',
]

LEGITIMATE_URLS = [
    'https://www.google.com',
    'https://www.amazon.com',
    'https://www.facebook.com',
    'https://www.github.com',
    'https://www.wikipedia.org',
    'https://www.youtube.com',
    'https://www.twitter.com',
    'https://www.linkedin.com',
    'https://www.stackoverflow.com',
    'https://www.reddit.com',
    'https://www.paypal.com',
    'https://www.ebay.com',
    'https://www.apple.com',
    'https://www.microsoft.com',
    'https://www.netflix.com',
    'https://www.gmail.com',
    'https://www.dropbox.com',
    'https://www.slack.com',
    'https://www.github.com/login',
    'https://accounts.google.com/login',
]

def train_model():
    """Train and save the Random Forest model"""
    
    print("Extracting features from URLs...")
    
    # Extract features
    X = []
    y = []
    
    # Add phishing URLs
    for url in PHISHING_URLS:
        try:
            features = extract_features(url)
            X.append(features_to_list(features))
            y.append(1)  # 1 = phishing
        except Exception as e:
            print(f"Error processing phishing URL {url}: {e}")
    
    # Add legitimate URLs
    for url in LEGITIMATE_URLS:
        try:
            features = extract_features(url)
            X.append(features_to_list(features))
            y.append(0)  # 0 = legitimate
        except Exception as e:
            print(f"Error processing legitimate URL {url}: {e}")
    
    X = np.array(X)
    y = np.array(y)
    
    print(f"Total samples: {len(X)}")
    print(f"Phishing samples: {sum(y)}")
    print(f"Legitimate samples: {len(y) - sum(y)}")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Train Random Forest
    print("\nTraining Random Forest model...")
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )
    
    model.fit(X_train, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"\nModel Accuracy: {accuracy:.2%}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Legitimate', 'Phishing']))
    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, y_pred))
    
    # Feature importance
    print("\nFeature Importance:")
    feature_names = get_feature_names()
    importances = model.feature_importances_
    for name, importance in sorted(zip(feature_names, importances), key=lambda x: x[1], reverse=True):
        print(f"  {name}: {importance:.4f}")
    
    # Save model
    model_dir = os.path.join(os.path.dirname(__file__), 'models')
    os.makedirs(model_dir, exist_ok=True)
    
    model_path = os.path.join(model_dir, 'phishing_model.pkl')
    with open(model_path, 'wb') as f:
        pickle.dump(model, f)
    
    print(f"\nModel saved to {model_path}")
    
    return model


if __name__ == '__main__':
    train_model()
