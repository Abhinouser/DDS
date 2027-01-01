import ipaddress
from urllib.parse import urlsplit
FEATURE_NAMES = ["url_length", "domain_length", "dots", "hyphens", "digits", "has_ip", "https", "subdomains", "special_chars", "suspicious_terms", "at_symbol", "double_slash_path"]
SUSPICIOUS = ("login", "verify", "secure", "account", "update", "banking", "confirm", "password", "wallet", "signin")
def extract_features(url):
    parts = urlsplit(url if "://" in url else "http://" + url)
    host = parts.hostname or ""
    try: ipaddress.ip_address(host); has_ip = 1
    except ValueError: has_ip = 0
    return [len(url), len(host), url.count("."), url.count("-"), sum(c.isdigit() for c in url), has_ip, int(parts.scheme.lower() == "https"), max(0, len(host.split(".")) - 2), sum(not c.isalnum() for c in url), sum(term in url.lower() for term in SUSPICIOUS), int("@" in url), int("//" in parts.path)]
def feature_dict(url): return dict(zip(FEATURE_NAMES, extract_features(url)))
