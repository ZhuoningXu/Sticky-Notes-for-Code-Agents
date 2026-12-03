"""Small standard-library-only project for a live coding demonstration."""
import re

_DURATION = re.compile(
    r'\s*(?:(\d+)\s*h)?\s*(?:(\d+)\s*m)?\s*(?:(\d+)\s*s)?\s*',
    re.IGNORECASE,
)


def parse_duration(text):
    """Parse hours/minutes/seconds such as '1h2m3s' or ' 1H 2M 3S '.

    Units must appear in h, m, s order and each at most once. Values are
    nonnegative whole numbers; surrounding whitespace is allowed. Returns
    integer seconds and raises ValueError for anything else.
    """
    if not isinstance(text, str):
        raise ValueError('Invalid duration')
    match = _DURATION.fullmatch(text)
    if not match or not any(match.groups()):
        raise ValueError('Invalid duration')
    hours, minutes, seconds = match.groups()
    return int(hours or 0) * 3600 + int(minutes or 0) * 60 + int(seconds or 0)
