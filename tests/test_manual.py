#!/usr/bin/env python3
"""Manual test script to verify the API functionality."""

import sys
sys.path.append('.')

from src.cleaner import content_cleaner

def test_cleaning():
    """Test the cleaning functionality manually."""
    
    # Test text with various problematic characters
    test_text = """
    <div><p>Hello\u2014world</p><span style="color: red;">test</span></div>
    <p></p>
    Some--text\u200Bwith\u00A0invisible   spaces
    Control\x01chars\x1F here
    """
    
    print("Original text:")
    print(repr(test_text))
    print("\nOriginal text (visible):")
    print(test_text)
    
    cleaned = content_cleaner.clean_text(test_text)
    
    print("\nCleaned text:")
    print(repr(cleaned))
    print("\nCleaned text (visible):")
    print(cleaned)
    
    print(f"\nLength reduction: {len(test_text)} -> {len(cleaned)} characters")

if __name__ == "__main__":
    test_cleaning()
