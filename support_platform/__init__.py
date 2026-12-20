"""Arabic AI customer-support platform (retrieval-based, original code)."""
from .engine import Answer, Citation, SupportEngine
from .kb import Passage
from .store import Store
from .tfidf import TfidfIndex

__all__ = ["Answer", "Citation", "Passage", "Store", "SupportEngine",
           "TfidfIndex"]
__version__ = "1.0.0"
