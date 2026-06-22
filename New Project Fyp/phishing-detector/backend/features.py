"""
Feature extraction for phishing detection
"""
import re
from urllib.parse import urlparse
import requests

def extract_features(url):
    """
    Extract features from a URL for phishing detection
    
    Args:
        url (str): URL to analyze
        
    Returns:
        dict: Dictionary containing extracted features
    """
    
    features = {}
    
    try:
        parsed = urlparse(url)
        
        # 1. URL Length
        features['url_length'] = len(url)
        
        # 2. Presence of '@' symbol (used to hide domain)
        features['has_at_symbol'] = 1 if '@' in url else 0
        
        # 3. Presence of '//'
        features['double_slash_in_path'] = 1 if url.count('//') > 1 else 0
        
        # 4. IP address instead of domain
        features['has_ip_address'] = 1 if _is_ip_address(parsed.netloc) else 0
        
        # 5. Number of dots in domain
        features['num_dots_in_domain'] = parsed.netloc.count('.')
        
        # 6. Hyphen in domain (legitimate domains rarely use many hyphens)
        features['num_hyphens_in_domain'] = parsed.netloc.count('-')
        
        # 7. Port specification
        features['has_port'] = 1 if ':' in parsed.netloc and not features['has_ip_address'] else 0
        
        # 8. HTTPS usage
        features['is_https'] = 1 if parsed.scheme == 'https' else 0
        
        # 9. URL path length
        features['path_length'] = len(parsed.path)
        
        # 10. Number of query parameters
        features['num_query_params'] = len(parsed.query.split('&')) if parsed.query else 0
        
        # 11. Presence of suspicious characters
        features['has_suspicious_chars'] = _count_suspicious_chars(url)
        
        # 12. URL contains "bit.ly" or similar shorteners
        features['is_shortener'] = 1 if _is_url_shortener(parsed.netloc) else 0
        
        # 13. Domain age and reputation (placeholder - would need API)
        features['domain_reputation_score'] = 0.5  # Neutral by default
        
        # 14. Entropy of domain name
        features['domain_entropy'] = _calculate_entropy(parsed.netloc)
        
        # 15. Average length of domain labels
        domain_parts = parsed.netloc.split('.')
        features['avg_domain_label_length'] = sum(len(p) for p in domain_parts) / len(domain_parts) if domain_parts else 0
        
        # 16. Number of subdomains
        features['num_subdomains'] = len(domain_parts) - 2 if len(domain_parts) > 2 else 0
        
        # 17. Abnormal TLD usage
        features['has_unusual_tld'] = _has_unusual_tld(parsed.netloc)
        
    except Exception as e:
        print(f"Error extracting features: {e}")
        # Return default safe features on error
        features = {key: 0 for key in range(1, 18)}
    
    return features


def _is_ip_address(domain):
    """Check if domain is an IP address"""
    pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
    return bool(re.match(pattern, domain))


def _count_suspicious_chars(url):
    """Count suspicious characters in URL"""
    suspicious = ['%', '&', '!', '?', '=', '@', '#', '$', '^']
    return sum(url.count(char) for char in suspicious)


def _is_url_shortener(domain):
    """Check if domain is a known URL shortener"""
    shorteners = ['bit.ly', 'tinyurl.com', 'goo.gl', 'ow.ly', 'short.link', 'is.gd']
    return any(shortener in domain for shortener in shorteners)


def _calculate_entropy(text):
    """Calculate Shannon entropy of a string"""
    if not text:
        return 0
    
    char_freq = {}
    for char in text:
        char_freq[char] = char_freq.get(char, 0) + 1
    
    entropy = 0
    for freq in char_freq.values():
        probability = freq / len(text)
        entropy -= probability * (probability ** 0.5)  # Simplified entropy
    
    return entropy


def _has_unusual_tld(domain):
    """Check if domain has unusual TLD"""
    common_tlds = ['.com', '.org', '.net', '.edu', '.gov', '.co.uk', '.de', '.fr', '.it', '.es', '.info', '.io']
    return 1 if not any(domain.endswith(tld) for tld in common_tlds) else 0


def get_feature_names():
    """Get list of feature names in order"""
    return [
        'url_length',
        'has_at_symbol',
        'double_slash_in_path',
        'has_ip_address',
        'num_dots_in_domain',
        'num_hyphens_in_domain',
        'has_port',
        'is_https',
        'path_length',
        'num_query_params',
        'has_suspicious_chars',
        'is_shortener',
        'domain_reputation_score',
        'domain_entropy',
        'avg_domain_label_length',
        'num_subdomains',
        'has_unusual_tld'
    ]


def features_to_list(features_dict):
    """Convert features dictionary to ordered list"""
    feature_names = get_feature_names()
    return [features_dict.get(name, 0) for name in feature_names]
