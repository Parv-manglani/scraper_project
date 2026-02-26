import urllib.robotparser
from urllib.parse import urlparse


def is_allowed(url, user_agent="*"):
    parsed = urlparse(url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"

    rp = urllib.robotparser.RobotFileParser()
    rp.set_url(robots_url)

    try:
        rp.read()
    except:
        return False, "robots.txt unreachable"

    if not rp.can_fetch(user_agent, url):
        return False, "disallowed by robots.txt"

    return True, "allowed"