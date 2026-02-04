"""
LaTeX Rendering Utilities
Helper functions for detecting and rendering LaTeX math equations.
"""

import re
from typing import List, Tuple


class LaTeXRenderer:
    """Handle LaTeX equation detection and rendering."""
    
    # Regex patterns for LaTeX detection
    DISPLAY_MATH_PATTERN = re.compile(r'\$\$(.*?)\$\$', re.DOTALL)
    INLINE_MATH_PATTERN = re.compile(r'(?<!\$)\$(?!\$)(.*?)(?<!\$)\$(?!\$)')
    
    @staticmethod
    def has_latex(text: str) -> bool:
        """
        Check if text contains LaTeX equations.
        
        Args:
            text: Text to check
            
        Returns:
            True if LaTeX found, False otherwise
        """
        return bool(LaTeXRenderer.DISPLAY_MATH_PATTERN.search(text) or 
                   LaTeXRenderer.INLINE_MATH_PATTERN.search(text))
    
    @staticmethod
    def extract_equations(text: str) -> Tuple[List[str], List[str]]:
        """
        Extract display and inline equations from text.
        
        Args:
            text: Text containing LaTeX
            
        Returns:
            Tuple of (display_equations, inline_equations)
        """
        display_eqs = LaTeXRenderer.DISPLAY_MATH_PATTERN.findall(text)
        inline_eqs = LaTeXRenderer.INLINE_MATH_PATTERN.findall(text)
        
        return display_eqs, inline_eqs
    
    @staticmethod
    def split_text_and_math(text: str) -> List[Tuple[str, str]]:
        """
        Split text into segments with type markers (text/display_math/inline_math).
        
        Args:
            text: Text potentially containing LaTeX
            
        Returns:
            List of (content, type) tuples where type is 'text', 'display', or 'inline'
        """
        segments = []
        last_end = 0
        
        # First, find all display math ($$...$$)
        for match in LaTeXRenderer.DISPLAY_MATH_PATTERN.finditer(text):
            start, end = match.span()
            
            # Add text before this equation
            if start > last_end:
                text_segment = text[last_end:start]
                if text_segment.strip():
                    segments.append((text_segment, 'text'))
            
            # Add the equation
            segments.append((match.group(1), 'display'))
            last_end = end
        
        # Add remaining text
        remaining_text = text[last_end:]
        
        # Now process inline math in the remaining text
        if remaining_text:
            last_pos = 0
            for match in LaTeXRenderer.INLINE_MATH_PATTERN.finditer(remaining_text):
                start, end = match.span()
                
                # Add text before this equation
                if start > last_pos:
                    text_segment = remaining_text[last_pos:start]
                    if text_segment.strip():
                        segments.append((text_segment, 'text'))
                
                # Add the inline equation
                segments.append((match.group(1), 'inline'))
                last_pos = end
            
            # Add final text
            if last_pos < len(remaining_text):
                final_text = remaining_text[last_pos:]
                if final_text.strip():
                    segments.append((final_text, 'text'))
        
        # If no segments found, return original text
        if not segments:
            segments.append((text, 'text'))
        
        return segments
    
    @staticmethod
    def format_for_streamlit(text: str) -> List[Tuple[str, str]]:
        """
        Format text with LaTeX for Streamlit rendering.
        
        Args:
            text: Text with LaTeX equations
            
        Returns:
            List of (content, render_type) where render_type is 'markdown' or 'latex'
        """
        if not LaTeXRenderer.has_latex(text):
            return [(text, 'markdown')]
        
        segments = LaTeXRenderer.split_text_and_math(text)
        formatted = []
        
        for content, seg_type in segments:
            if seg_type == 'display':
                formatted.append((content, 'latex'))
            elif seg_type == 'inline':
                # For inline math, keep in markdown with $ delimiters
                formatted.append((f'${content}$', 'markdown'))
            else:
                formatted.append((content, 'markdown'))
        
        return formatted


if __name__ == "__main__":
    # Test LaTeX detection
    test_texts = [
        "The quadratic formula is $x = \\frac{-b \\pm \\sqrt{b^2-4ac}}{2a}$",
        "Einstein's equation: $$E = mc^2$$",
        "Mixed: $F = ma$ and $$\\nabla \\cdot E = \\frac{\\rho}{\\epsilon_0}$$",
        "No math here, just plain text."
    ]
    
    renderer = LaTeXRenderer()
    
    for i, text in enumerate(test_texts, 1):
        print(f"\nTest {i}: {text[:50]}...")
        print(f"Has LaTeX: {renderer.has_latex(text)}")
        
        if renderer.has_latex(text):
            display, inline = renderer.extract_equations(text)
            print(f"Display equations: {display}")
            print(f"Inline equations: {inline}")
            
            segments = renderer.split_text_and_math(text)
            print(f"Segments: {segments}")
