"""Small standard-library-only project for a live coding demonstration."""
import re


def parse_duration(text):
    """Parse compact lower-case minutes/seconds, for example '2m30s'."""
    if not isinstance(text, str):
        raise ValueError('Invalid duration')
    match = re.fullmatch(r'(?:(\d+)m)?(?:(\d+)s)?', text)
    if not match or not any(match.groups()):
        raise ValueError('Invalid duration')
    minutes, seconds = match.groups()
    return int(minutes or 0) * 60 + int(seconds or 0)
