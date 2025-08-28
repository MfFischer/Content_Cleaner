"""Core text cleaning functionality to remove AI watermarks and unwanted characters."""

import re
import logging
from typing import Dict, Set
from bs4 import BeautifulSoup
import bleach

logger = logging.getLogger(__name__)


class ContentCleaner:
    """Main class for cleaning text content from AI watermarks and unwanted characters."""
    
    def __init__(self):
        """Initialize the content cleaner with predefined character mappings."""
        # All Unicode characters to remove (from challenge specification)
        self.unicode_chars_to_remove: Set[str] = {
            '\u2014',  # EM DASH —
            '\u2003',  # EM SPACE
            '\u2013',  # EN DASH –
            '\u2018',  # LEFT SINGLE QUOTATION MARK '
            '\u2019',  # RIGHT SINGLE QUOTATION MARK '
            '\u201C',  # LEFT DOUBLE QUOTATION MARK "
            '\u201D',  # RIGHT DOUBLE QUOTATION MARK "
            '\u200B',  # ZERO WIDTH SPACE
            '\u2002',  # EN SPACE
            '\u00A0',  # NO-BREAK SPACE
            '\u202F',  # NARROW NO-BREAK SPACE
            '\u2060',  # WORD JOINER
            '\u200C',  # ZERO WIDTH NON-JOINER
            '\u200D',  # ZERO WIDTH JOINER
            '\u200E',  # LEFT-TO-RIGHT MARK
            '\u200F',  # RIGHT-TO-LEFT MARK
            '\uFEFF',  # ZERO WIDTH NO-BREAK SPACE
            '\u2061',  # FUNCTION APPLICATION
            '\u2062',  # INVISIBLE TIMES
            '\u2063',  # INVISIBLE SEPARATOR
            '\u2064',  # INVISIBLE PLUS
            '\u180E',  # MONGOLIAN VOWEL SEPARATOR
            '\u2001',  # EM QUAD
            '\u2008',  # PUNCTUATION SPACE
            '\u2009',  # THIN SPACE
            '\u200A',  # HAIR SPACE
            '\u3164',  # HANGUL FILLER
            '\u2E3B',  # THREE-EM DASH ⸻
            '\u00AD',  # SOFT HYPHEN
            '\u202E',  # RIGHT-TO-LEFT OVERRIDE
            '\u2800',  # BRAILLE PATTERN BLANK
            '\u2011',  # NON-BREAKING HYPHEN
            '\u2212',  # MINUS SIGN −
            '\u02BC',  # MODIFIER LETTER APOSTROPHE ʼ
        }
        
        # Dash normalization patterns
        self.dash_patterns = [
            ('--+', '-'),           # Multiple hyphens
            ('\u2014', '-'),        # EM DASH
            ('\u2013', '-'),        # EN DASH
            ('\u2E3B', '-'),        # THREE-EM DASH
            ('\u2212', '-'),        # MINUS SIGN
            ('\u2011', '-'),        # NON-BREAKING HYPHEN
        ]
        
        # Compile regex patterns for performance
        self._compile_patterns()
    
    def _compile_patterns(self) -> None:
        """Compile regex patterns for better performance."""
        # Pattern for control characters (< U+001F)
        self.control_chars_pattern = re.compile(r'[\x00-\x1F]')
        
        # Pattern for multiple spaces
        self.multiple_spaces_pattern = re.compile(r' {2,}')
        
        # Pattern for double br tags
        self.double_br_pattern = re.compile(r'(<br\s*/?>\s*){2,}', re.IGNORECASE)
    
    def remove_unicode_watermarks(self, text: str) -> str:
        """Remove all specified Unicode watermark characters."""
        for char in self.unicode_chars_to_remove:
            text = text.replace(char, '')
        return text
    
    def remove_control_characters(self, text: str) -> str:
        """Remove all control characters below U+001F."""
        return self.control_chars_pattern.sub('', text)
    
    def normalize_dashes(self, text: str) -> str:
        """Normalize all dash variants to single hyphen."""
        for pattern, replacement in self.dash_patterns:
            if pattern.startswith('--'):
                text = re.sub(pattern, replacement, text)
            else:
                text = text.replace(pattern, replacement)
        return text
    
    def clean_html(self, text: str) -> str:
        """Clean problematic HTML tags and inline styles."""
        # First pass: Remove double <br> sequences
        text = self.double_br_pattern.sub('<br>', text)
        
        # Parse with BeautifulSoup for advanced cleaning
        soup = BeautifulSoup(text, 'html.parser')
        
        # Remove empty paragraphs
        for p in soup.find_all('p'):
            if not p.get_text(strip=True):
                p.decompose()
        
        # Remove span tags with style attributes (Word garbage)
        for span in soup.find_all('span'):
            if span.get('style'):
                span.unwrap()  # Remove tag but keep content
        
        # Remove divs (as specified in challenge)
        for div in soup.find_all('div'):
            div.unwrap()
        
        # Use bleach to clean remaining problematic tags and attributes
        allowed_tags = ['p', 'br', 'a', 'strong', 'em', 'ul', 'ol', 'li']
        allowed_attributes = {'a': ['href']}
        
        cleaned_html = bleach.clean(
            str(soup),
            tags=allowed_tags,
            attributes=allowed_attributes,
            strip=True
        )
        
        return cleaned_html
    
    def remove_double_spaces(self, text: str) -> str:
        """Remove multiple consecutive spaces."""
        return self.multiple_spaces_pattern.sub(' ', text)
    
    def clean_text(self, text: str) -> str:
        """
        Main cleaning method that applies all cleaning rules.
        
        Args:
            text: Raw text content to clean
            
        Returns:
            Cleaned text content
        """
        if not text:
            return ""
        
        logger.info("Starting text cleaning process", extra={"input_length": len(text)})
        
        # Apply cleaning steps in order
        cleaned = text
        
        # 1. Remove Unicode watermarks
        cleaned = self.remove_unicode_watermarks(cleaned)
        
        # 2. Remove control characters
        cleaned = self.remove_control_characters(cleaned)
        
        # 3. Clean HTML
        cleaned = self.clean_html(cleaned)
        
        # 4. Normalize dashes
        cleaned = self.normalize_dashes(cleaned)
        
        # 5. Remove double spaces
        cleaned = self.remove_double_spaces(cleaned)
        
        # 6. Strip leading/trailing whitespace
        cleaned = cleaned.strip()
        
        logger.info("Text cleaning completed", extra={
            "input_length": len(text),
            "output_length": len(cleaned),
            "reduction_percent": round((1 - len(cleaned) / len(text)) * 100, 2) if text else 0
        })
        
        return cleaned


# Global cleaner instance
content_cleaner = ContentCleaner()
