// Phishing Detector Frontend JavaScript

const API_BASE = '/api';

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    loadModelInfo();
    document.getElementById('analyzeForm').addEventListener('submit', analyzeURL);
});

/**
 * Analyze URL
 */
function analyzeURL(e) {
    e.preventDefault();

    const url = document.getElementById('urlInput').value.trim();

    if (!url) {
        alert('Please enter a URL');
        return;
    }

    // Show loading spinner
    document.getElementById('loadingSpinner').style.display = 'block';
    document.getElementById('resultsContainer').style.display = 'none';

    // Disable button
    document.getElementById('analyzeBtn').disabled = true;

    fetch(`${API_BASE}/analyze`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ url: url })
    })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                alert('Error: ' + data.error);
                return;
            }

            displayResults(data);
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Error analyzing URL: ' + error);
        })
        .finally(() => {
            document.getElementById('loadingSpinner').style.display = 'none';
            document.getElementById('analyzeBtn').disabled = false;
        });
}

/**
 * Display results
 */
function displayResults(data) {
    const resultUrl = document.getElementById('resultUrl');
    const riskAlert = document.getElementById('riskAlert');
    const riskLevel = document.getElementById('riskLevel');
    const riskIcon = document.getElementById('riskIcon');
    const confidenceBar = document.getElementById('confidenceBar');
    const confidenceText = document.getElementById('confidenceText');
    const recommendationsList = document.getElementById('recommendationsList');
    const featuresGrid = document.getElementById('featuresGrid');
    const modelType = document.getElementById('modelType');

    // URL
    resultUrl.textContent = data.url;

    // Risk Level
    let alertClass = 'alert-success';
    let iconClass = '✅';

    if (data.is_phishing) {
        if (data.risk_level === 'Critical') {
            alertClass = 'alert-danger';
            iconClass = '🛑';
        } else if (data.risk_level === 'High') {
            alertClass = 'alert-danger';
            iconClass = '⚠️';
        } else {
            alertClass = 'alert-warning';
            iconClass = '⚠️';
        }
    }

    riskAlert.className = `alert mb-3 ${alertClass}`;
    riskIcon.textContent = iconClass;
    riskLevel.textContent = data.risk_level + ' Risk - ' + (data.is_phishing ? 'PHISHING' : 'LEGITIMATE');

    // Confidence
    const confidence = data.confidence * 100;
    confidenceBar.style.width = confidence + '%';
    confidenceBar.className = 'progress-bar';

    if (data.is_phishing) {
        confidenceBar.classList.add('bg-danger');
    } else if (confidence < 70) {
        confidenceBar.classList.add('bg-warning');
    } else {
        confidenceBar.classList.add('bg-success');
    }

    confidenceText.textContent = confidence.toFixed(1) + '% confident this is ' + (data.is_phishing ? 'PHISHING' : 'legitimate');

    // Features
    displayFeatures(data.features, featuresGrid);

    // Recommendations
    recommendationsList.innerHTML = '';
    data.recommendations.forEach(rec => {
        const li = document.createElement('li');
        li.textContent = rec;
        recommendationsList.appendChild(li);
    });

    // Model Type
    modelType.textContent = data.model_type || 'Random Forest';

    // Show results
    document.getElementById('resultsContainer').style.display = 'block';
}

/**
 * Display features
 */
function displayFeatures(features, container) {
    container.innerHTML = '';

    const featureOrder = [
        'is_https',
        'has_at_symbol',
        'has_ip_address',
        'is_shortener',
        'double_slash_in_path',
        'has_port',
        'num_dots_in_domain',
        'num_hyphens_in_domain',
        'has_unusual_tld',
        'url_length',
        'path_length',
        'num_query_params',
        'has_suspicious_chars',
        'domain_entropy',
        'num_subdomains',
        'avg_domain_label_length',
        'domain_reputation_score'
    ];

    const featureLabels = {
        'is_https': 'HTTPS Protocol',
        'has_at_symbol': 'Contains @ Symbol',
        'has_ip_address': 'IP Address Used',
        'is_shortener': 'URL Shortener',
        'double_slash_in_path': 'Double Slash Path',
        'has_port': 'Custom Port',
        'num_dots_in_domain': 'Dots in Domain',
        'num_hyphens_in_domain': 'Hyphens in Domain',
        'has_unusual_tld': 'Unusual TLD',
        'url_length': 'URL Length',
        'path_length': 'Path Length',
        'num_query_params': 'Query Parameters',
        'has_suspicious_chars': 'Suspicious Characters',
        'domain_entropy': 'Domain Entropy',
        'num_subdomains': 'Subdomains',
        'avg_domain_label_length': 'Avg Label Length',
        'domain_reputation_score': 'Reputation Score'
    };

    featureOrder.forEach(key => {
        const value = features[key];
        const label = featureLabels[key] || key;

        const col = document.createElement('div');
        col.className = 'col-md-6 col-lg-4';

        const badge = document.createElement('div');
        badge.className = 'feature-badge';

        if (typeof value === 'boolean' || (typeof value === 'number' && (value === 0 || value === 1))) {
            const boolValue = value === 1 || value === true;
            badge.classList.add(boolValue ? 'true' : 'false');
            badge.innerHTML = `<strong>${label}</strong><br><small>${boolValue ? 'Yes' : 'No'}</small>`;
        } else {
            badge.classList.add(value > 0 ? 'true' : 'false');
            badge.innerHTML = `<strong>${label}</strong><br><small>${typeof value === 'number' ? value.toFixed(2) : value}</small>`;
        }

        col.appendChild(badge);
        container.appendChild(col);
    });
}

/**
 * Load model info
 */
function loadModelInfo() {
    fetch(`${API_BASE}/model-info`)
        .then(response => response.json())
        .then(data => {
            console.log('Model Info:', data);
        })
        .catch(error => {
            console.error('Error loading model info:', error);
        });
}

/**
 * Test URL
 */
function testURL(url) {
    document.getElementById('urlInput').value = url;
    document.getElementById('analyzeForm').dispatchEvent(new Event('submit'));
}

/**
 * Copy URL to clipboard
 */
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        alert('Copied to clipboard!');
    });
}
