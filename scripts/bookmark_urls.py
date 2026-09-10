"""URL checks for browser exports; no DNS or account access."""
from ipaddress import ip_address
from urllib.parse import urlparse


def is_local_url(url: str) -> bool:
    host = (urlparse(url).hostname or "").lower().rstrip(".")
    if host == "localhost" or host.endswith((".localhost", ".local", ".internal")):
        return True
    try:
        return not ip_address(host).is_global
    except ValueError:
        return bool(host) and "." not in host


def validate_url(url: str, *, https_only: bool = False) -> None:
    parsed = urlparse(url)
    schemes = {"https"} if https_only else {"http", "https"}
    if parsed.scheme not in schemes or not parsed.hostname:
        raise ValueError("bookmark URL must be an absolute HTTP(S) URL")
    if parsed.username is not None or parsed.password is not None or is_local_url(url):
        raise ValueError("local or credential-bearing URL cannot be exported")
    # Accessing port validates malformed/out-of-range ports too.
    parsed.port
