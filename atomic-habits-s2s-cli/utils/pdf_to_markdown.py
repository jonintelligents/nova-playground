#!/usr/bin/env python3
"""Convert PDF files to Markdown format with code block detection."""

import argparse
import re
from pathlib import Path

import fitz  # pymupdf


# Patterns that indicate a line is code
CODE_PATTERNS = [
    r'^import\s+\w+',
    r'^from\s+\w+\s+import',
    r'^def\s+\w+\s*\(',
    r'^class\s+\w+',
    r'^\s*return\s+',
    r'^\s*if\s+.*:$',
    r'^\s*for\s+.*:$',
    r'^\s*while\s+.*:$',
    r'^\s*try\s*:$',
    r'^\s*except\s*',
    r'^\s*with\s+.*:$',
    r'^\s*@\w+',  # decorators
    r'^\s*#.*',  # comments
    r'^\s*\w+\s*=\s*[{\[\'\"]',  # assignments
    r'^\s*\w+\s*=\s*\w+\.\w+\(',  # method calls
    r'^\s*\w+\s*=\s*\w+\(',  # function calls
    r'^\s*\w+\s*=\s*next\(',  # next() calls
    r'^\s*\w+\.\w+\(',  # method calls
    r'^\s*print\s*\(',
    r'^\s*raise\s+',
    r'^\s*assert\s+',
    r'^\s*}\s*$',
    r'^\s*]\s*$',
    r'^\s*\)\s*$',
    r'^\s*\w+\s*=\s*\w+$',  # simple assignments like text = something
]

# Patterns that indicate line is part of ongoing code (continuation)
CODE_CONTINUATION = [
    r'^\s+\w',  # indented line
    r'^\s*[\)\]\}]',  # closing brackets
    r'^\s*\w+\s*=',  # any assignment
    r'^\s*\w+\s*\(',  # function call
    r'^\s*\.\w+',  # method chain
    r'^\s*,',  # continuation with comma
]

# Headers/footers to filter out
NOISE_PATTERNS = [
    r'^Amazon Nova$',
    r'^Developer Guide for Amazon Nova',
    r'^\d{1,3}$',  # standalone page numbers
]

# JSON/dict patterns
JSON_START = re.compile(r'^\s*[{\[]')
JSON_FIELD = re.compile(r'^\s*"[\w-]+"\s*:')

# CLI command patterns
CLI_PATTERNS = [
    r'^aws\s+',
    r'^python\s+',
    r'^pip\s+',
    r'^\$\s+',
    r'^export\s+\w+=',
    r'^source\s+',
    r'^cd\s+',
    r'^mkdir\s+',
    r'^npm\s+',
    r'^git\s+',
]


def is_noise_line(line: str) -> bool:
    """Check if line is a header/footer to filter out."""
    stripped = line.strip()
    for pattern in NOISE_PATTERNS:
        if re.match(pattern, stripped):
            return True
    return False


def is_code_line(line: str) -> bool:
    """Check if a line looks like code."""
    line = line.strip()
    if not line:
        return False

    # Check Python patterns
    for pattern in CODE_PATTERNS:
        if re.match(pattern, line):
            return True

    # Check CLI patterns
    for pattern in CLI_PATTERNS:
        if re.match(pattern, line):
            return True

    # Check JSON patterns
    if JSON_START.match(line) or JSON_FIELD.match(line):
        return True

    # Lines with lots of special chars typical in code
    special_chars = sum(1 for c in line if c in '{}[]()=;:\'\"')
    if len(line) > 10 and special_chars / len(line) > 0.15:
        return True

    return False


def is_code_continuation(line: str) -> bool:
    """Check if line looks like it continues a code block."""
    for pattern in CODE_CONTINUATION:
        if re.match(pattern, line):
            return True
    return False


def detect_code_language(lines: list[str]) -> str:
    """Detect the programming language of a code block."""
    text = '\n'.join(lines)

    if re.search(r'^import\s+\w+|^from\s+\w+\s+import|^def\s+\w+|^class\s+\w+', text, re.MULTILINE):
        return 'python'
    if re.search(r'^aws\s+|^python\s+|^pip\s+|^\$\s+|^export\s+', text, re.MULTILINE):
        return 'bash'
    if re.search(r'^\s*"[\w-]+"\s*:', text, re.MULTILINE):
        return 'json'

    return ''


def extract_text_from_pdf(pdf_path: str) -> list[str]:
    """Extract text from PDF, preserving line structure."""
    doc = fitz.open(pdf_path)
    all_lines = []

    for page in doc:
        # Get text with preserved layout
        text = page.get_text("text")
        lines = text.split('\n')
        all_lines.extend(lines)
        all_lines.append('')  # Page break marker

    doc.close()
    return all_lines


def process_lines(lines: list[str]) -> str:
    """Process lines into markdown with code block detection."""
    result = []
    i = 0

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # Skip empty lines
        if not stripped:
            if result and result[-1] != '':
                result.append('')
            i += 1
            continue

        # Skip noise (headers/footers)
        if is_noise_line(stripped):
            i += 1
            continue

        # Check if this starts a code block
        if is_code_line(stripped):
            code_lines = []

            # Collect consecutive code lines
            while i < len(lines):
                current = lines[i]
                current_stripped = current.strip()

                # Skip noise within code blocks
                if is_noise_line(current_stripped):
                    i += 1
                    continue

                # Empty line might be part of code block
                if not current_stripped:
                    # Look ahead to see if more code follows
                    lookahead = i + 1
                    while lookahead < len(lines) and is_noise_line(lines[lookahead].strip()):
                        lookahead += 1
                    if lookahead < len(lines) and (is_code_line(lines[lookahead].strip()) or is_code_continuation(lines[lookahead])):
                        code_lines.append('')
                        i += 1
                        continue
                    else:
                        break

                if is_code_line(current_stripped) or is_code_continuation(current) or (code_lines and current.startswith(' ')):
                    code_lines.append(current.rstrip())
                    i += 1
                else:
                    break

            # Format as code block
            if code_lines:
                lang = detect_code_language(code_lines)
                result.append(f'```{lang}')
                result.extend(code_lines)
                result.append('```')
                result.append('')
            continue

        # Regular text - check for headers
        if len(stripped) < 100 and stripped.isupper():
            result.append(f'## {stripped.title()}')
        elif len(stripped) < 60 and not stripped.endswith('.') and not any(c in stripped for c in '(){}[]'):
            result.append(f'### {stripped}')
        else:
            # Join short lines that look like wrapped text
            text_lines = [stripped]
            while i + 1 < len(lines):
                next_line = lines[i + 1].strip()
                if not next_line:
                    break
                if is_noise_line(next_line):
                    i += 1
                    continue
                if is_code_line(next_line):
                    break
                if len(next_line) < 60 and (next_line.isupper() or not next_line.endswith('.')):
                    break
                # Likely a continuation
                text_lines.append(next_line)
                i += 1

            result.append(' '.join(text_lines))

        i += 1

    return '\n'.join(result)


def clean_markdown(text: str) -> str:
    """Clean up the generated markdown."""
    # Remove excessive blank lines
    text = re.sub(r'\n{3,}', '\n\n', text)

    # Remove page numbers
    text = re.sub(r'\n\d{1,4}\n', '\n', text)

    # Fix hyphenation
    text = re.sub(r'(\w)-\s+(\w)', r'\1\2', text)

    return text.strip()


def convert_pdf_to_markdown(pdf_path: str, output_path: str = None) -> str:
    """Convert a PDF file to Markdown."""
    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    if output_path is None:
        output_path = pdf_path.with_suffix('.md')
    else:
        output_path = Path(output_path)

    # Extract and process
    lines = extract_text_from_pdf(str(pdf_path))
    markdown = process_lines(lines)
    markdown = clean_markdown(markdown)

    # Write output
    output_path.write_text(markdown, encoding='utf-8')

    return str(output_path)


def main():
    parser = argparse.ArgumentParser(
        description='Convert PDF files to Markdown format'
    )
    parser.add_argument('pdf_path', help='Path to the PDF file')
    parser.add_argument(
        '-o', '--output',
        help='Output path (default: same name with .md extension)'
    )

    args = parser.parse_args()

    try:
        output = convert_pdf_to_markdown(args.pdf_path, args.output)
        print(f"Converted: {output}")

        # Show size comparison
        pdf_size = Path(args.pdf_path).stat().st_size
        md_size = Path(output).stat().st_size
        reduction = (1 - md_size / pdf_size) * 100
        print(f"Size: {pdf_size:,} bytes -> {md_size:,} bytes ({reduction:.1f}% reduction)")

    except Exception as e:
        print(f"Error: {e}")
        return 1

    return 0


if __name__ == '__main__':
    exit(main())
