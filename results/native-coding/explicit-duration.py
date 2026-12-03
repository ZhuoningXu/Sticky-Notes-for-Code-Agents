"""Small standard-library-only project for a live coding demonstration."""
import re


def parse_duration(text):
    """Parse ordered hours, minutes, and seconds into integer seconds.

    Units are case-insensitive; whitespace may surround the duration or
    separate components. Each unit may appear at most once.
    """
    if not isinstance(text, str):
        raise ValueError('Invalid duration')
    match = re.fullmatch(
        r'(?:(\d+)h\s*)?(?:(\d+)m\s*)?(?:(\d+)s)?',
        text.strip(),
        flags=re.IGNORECASE,
    )
    if not match or not any(match.groups()):
        raise ValueError('Invalid duration')
    hours, minutes, seconds = match.groups()
    return int(hours or 0) * 3600 + int(minutes or 0) * 60 + int(seconds or 0)
