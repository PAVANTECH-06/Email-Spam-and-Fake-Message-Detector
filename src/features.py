import re
import string

_URL_RE = re.compile(r"https?://\S+|www\.\S+")
_HTML_TAG_RE = re.compile(r"<.*?>")
_NON_ASCII_RE = re.compile(r"[^\x00-\x7f]")

def clean_text(text: str) -> str:
    if not isinstance(text, str):
        return ""
    x = text.strip()
    x = _HTML_TAG_RE.sub(" ", x)
    x = _URL_RE.sub(" url ", x)
    x = x.replace("\n", " ").replace("\r", " ")
    x = _NON_ASCII_RE.sub(" ", x)
    x = x.translate(str.maketrans("", "", string.punctuation))
    x = re.sub(r"\d+", " number ", x)
    x = re.sub(r"\s+", " ", x)
    return x.lower().strip()
