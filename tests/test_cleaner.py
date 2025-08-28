"""Tests for the content cleaning functionality."""

import pytest
from src.cleaner import ContentCleaner


class TestContentCleaner:
    """Test cases for ContentCleaner class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.cleaner = ContentCleaner()
    
    def test_remove_unicode_watermarks(self):
        """Test removal of Unicode watermark characters."""
        # Test with EM DASH, EN DASH, and quotes
        text_with_watermarks = "Hello\u2014world\u2013test\u2018quote\u2019"
        expected = "Helloworldtestquote"
        result = self.cleaner.remove_unicode_watermarks(text_with_watermarks)
        assert result == expected
    
    def test_remove_invisible_characters(self):
        """Test removal of invisible Unicode characters."""
        # Test with zero-width spaces and other invisible chars
        text_with_invisible = "Hello\u200Bworld\u2060test\u200C\u200D"
        expected = "Helloworldtest"
        result = self.cleaner.remove_unicode_watermarks(text_with_invisible)
        assert result == expected
    
    def test_remove_control_characters(self):
        """Test removal of control characters below U+001F."""
        text_with_control = "Hello\x00\x01\x1Fworld"
        expected = "Helloworld"
        result = self.cleaner.remove_control_characters(text_with_control)
        assert result == expected
    
    def test_normalize_dashes(self):
        """Test normalization of different dash types."""
        text_with_dashes = "Hello--world—test–more\u2212minus"
        expected = "Hello-world-test-more-minus"
        result = self.cleaner.normalize_dashes(text_with_dashes)
        assert result == expected
    
    def test_clean_html_empty_paragraphs(self):
        """Test removal of empty paragraphs."""
        html_with_empty = "<p>Content</p><p></p><p>   </p><p>More content</p>"
        result = self.cleaner.clean_html(html_with_empty)
        assert "<p></p>" not in result
        assert "Content" in result
        assert "More content" in result
    
    def test_clean_html_span_styles(self):
        """Test removal of span tags with style attributes."""
        html_with_spans = '<p>Hello <span style="color: red;">world</span> test</p>'
        result = self.cleaner.clean_html(html_with_spans)
        assert 'style=' not in result
        assert 'world' in result
    
    def test_clean_html_double_br(self):
        """Test normalization of double <br> tags."""
        html_with_double_br = "Line1<br><br><br>Line2"
        result = self.cleaner.clean_html(html_with_double_br)
        # Should reduce multiple <br> to single
        assert "<br><br>" not in result
    
    def test_remove_double_spaces(self):
        """Test removal of multiple consecutive spaces."""
        text_with_spaces = "Hello    world   test"
        expected = "Hello world test"
        result = self.cleaner.remove_double_spaces(text_with_spaces)
        assert result == expected
    
    def test_clean_text_integration(self):
        """Test the complete cleaning pipeline."""
        dirty_text = """
        <div><p>Hello\u2014world</p><span style="color: red;">test</span></div>
        <p></p>
        Some--text\u200Bwith\u00A0invisible   spaces
        """
        
        result = self.cleaner.clean_text(dirty_text)
        
        # Should not contain problematic characters
        assert '\u2014' not in result  # EM DASH
        assert '\u200B' not in result  # ZERO WIDTH SPACE
        assert '\u00A0' not in result  # NO-BREAK SPACE
        assert 'style=' not in result  # No inline styles
        assert '--' not in result     # No double dashes
        assert '  ' not in result     # No double spaces
        
        # Should contain cleaned content
        assert 'Hello' in result
        assert 'world' in result
        assert 'test' in result
    
    def test_empty_text(self):
        """Test handling of empty text."""
        result = self.cleaner.clean_text("")
        assert result == ""
    
    def test_none_text(self):
        """Test handling of None input."""
        result = self.cleaner.clean_text(None)
        assert result == ""
