"""
EBook Translator Package
"""
from ebook_translator.translator import EBookTranslator
from ebook_translator.config import Config
from ebook_translator.epub_handler import EBookHandler
from ebook_translator.llm_translator import LLMTranslator
from ebook_translator.progress_manager import ProgressManager

__version__ = '1.0.0'
__all__ = [
    'EBookTranslator', 
    'Config',
    'EBookHandler',
    'LLMTranslator',
    'ProgressManager'
]
