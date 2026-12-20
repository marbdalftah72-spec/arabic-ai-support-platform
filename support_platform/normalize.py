"""Arabic/English text normalization for retrieval (original implementation)."""
import re
import unicodedata

_DIACRITICS = re.compile(r"[\u064b-\u0652\u0670\u0640]")
_EASTERN = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
_UNIFY = str.maketrans({
    "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا",
    "ى": "ي", "ئ": "ي", "ؤ": "و", "ة": "ه",
})
_TOKEN = re.compile(r"[a-z0-9]+|[\u0621-\u064a]+", re.UNICODE)

STOPWORDS = {
    # Arabic function words (normalized forms)
    "في", "من", "الي", "علي", "عن", "ما", "ماذا", "كيف", "هل", "هو", "هي",
    "انا", "نحن", "انت", "انتم", "هذا", "هذه", "ذلك", "التي", "الذي", "كان",
    "يكون", "مع", "بعد", "قبل", "عند", "لدي", "بين", "غير", "كل", "اي",
    "لو", "اذا", "لان", "لكن", "او", "ثم", "قد", "لقد", "لم", "لن", "لا",
    "اريد", "عايز", "عاوز", "ممكن", "لو", "سمحت", "من", "فضلك", "شكرا",
    # English function words
    "the", "a", "an", "is", "are", "was", "were", "what", "how", "when",
    "where", "which", "who", "can", "could", "please", "i", "you", "we",
    "to", "of", "in", "on", "for", "and", "or", "with", "do", "does",
}


def normalize_text(text: str) -> str:
    """Unify Arabic letter variants, digits, case and whitespace."""
    if not text:
        return ""
    text = unicodedata.normalize("NFKC", str(text))
    text = text.translate(_EASTERN).translate(_UNIFY)
    text = _DIACRITICS.sub("", text)
    return re.sub(r"\s+", " ", text.lower()).strip()


def _light_stem(token: str) -> str:
    """Very light Arabic affix trimming; deliberately conservative."""
    if len(token) > 4 and token.startswith("ال"):
        token = token[2:]
    if len(token) > 4 and token.startswith("وال"):
        token = token[3:]
    for suffix in ("ات", "ون", "ين", "ها", "هم", "نا", "ي"):
        if len(token) > 4 and token.endswith(suffix):
            token = token[: -len(suffix)]
            break
    return token


def tokenize(text: str, *, remove_stopwords: bool = True, stem: bool = True) -> list[str]:
    tokens = _TOKEN.findall(normalize_text(text))
    out: list[str] = []
    for tok in tokens:
        if remove_stopwords and tok in STOPWORDS:
            continue
        if stem and re.fullmatch(r"[\u0621-\u064a]+", tok):
            tok = _light_stem(tok)
        if len(tok) >= 2 or tok.isdigit():
            out.append(tok)
    return out


def detect_language(text: str) -> str:
    arabic = len(re.findall(r"[\u0600-\u06ff]", text or ""))
    latin = len(re.findall(r"[A-Za-z]", text or ""))
    if arabic == 0 and latin == 0:
        return "unknown"
    return "ar" if arabic >= latin else "en"
