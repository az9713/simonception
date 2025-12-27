#!/usr/bin/env python3
"""
extract_har.py - Extract response bodies from HAR files

This script parses HTTP Archive (HAR) files and extracts the response
content from each entry into separate files for easier searching and analysis.

Usage:
    python extract_har.py data/raw/theaidigest-org-village.har \
        --output-dir data/extracted/responses \
        --manifest data/extracted/manifest.json

Part of the Simon Willison forensics workflow recreation.
"""

import argparse
import base64
import json
import re
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse


def slugify(text: str, max_length: int = 50) -> str:
    """Convert text to a safe filename slug."""
    # Remove protocol and common prefixes
    text = re.sub(r'^https?://', '', text)
    # Replace non-alphanumeric with underscores
    text = re.sub(r'[^a-zA-Z0-9]+', '_', text)
    # Remove leading/trailing underscores
    text = text.strip('_')
    # Truncate
    return text[:max_length]


def extract_har(har_path: str, output_dir: str, manifest_path: str,
                filter_mime: str = None) -> dict:
    """
    Extract response bodies from a HAR file.

    Args:
        har_path: Path to the HAR file
        output_dir: Directory to write extracted files
        manifest_path: Path for the manifest JSON file
        filter_mime: Optional MIME type filter (e.g., "application/json")

    Returns:
        Manifest dict with metadata about extracted files
    """
    # Read HAR file
    with open(har_path, 'r', encoding='utf-8') as f:
        har_data = json.load(f)

    log = har_data.get('log', {})
    entries = log.get('entries', [])

    # Prepare manifest
    manifest = {
        'source': str(har_path),
        'extracted_at': datetime.utcnow().isoformat() + 'Z',
        'har_version': log.get('version', 'unknown'),
        'creator': log.get('creator', {}),
        'total_entries': len(entries),
        'extracted_count': 0,
        'files': []
    }

    # Create output directory
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    for idx, entry in enumerate(entries):
        request = entry.get('request', {})
        response = entry.get('response', {})
        content = response.get('content', {})

        url = request.get('url', '')
        mime_type = content.get('mimeType', '')
        text = content.get('text', '')

        # Skip if no content
        if not text:
            continue

        # Apply MIME filter if specified
        if filter_mime and filter_mime not in mime_type:
            continue

        # Handle base64 encoding
        encoding = content.get('encoding', '')
        if encoding == 'base64':
            try:
                text = base64.b64decode(text).decode('utf-8', errors='replace')
            except Exception as e:
                print(f"Warning: Failed to decode base64 for entry {idx}: {e}")
                continue

        # Generate filename
        parsed_url = urlparse(url)
        url_slug = slugify(parsed_url.path or parsed_url.netloc)

        # Determine extension based on MIME type
        if 'json' in mime_type:
            ext = '.json'
        elif 'javascript' in mime_type:
            ext = '.js'
        elif 'html' in mime_type:
            ext = '.html'
        else:
            ext = '.txt'

        filename = f"{idx:03d}_{url_slug}{ext}"
        file_path = output_path / filename

        # Try to pretty-print JSON
        output_text = text
        if 'json' in mime_type:
            try:
                parsed_json = json.loads(text)
                output_text = json.dumps(parsed_json, indent=2, ensure_ascii=False)
            except json.JSONDecodeError:
                pass  # Keep original text

        # Write file
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(output_text)

        # Add to manifest
        manifest['files'].append({
            'index': idx,
            'filename': filename,
            'url': url,
            'method': request.get('method', 'GET'),
            'status': response.get('status'),
            'mime_type': mime_type,
            'size': len(text),
            'timestamp': entry.get('startedDateTime', '')
        })
        manifest['extracted_count'] += 1

        print(f"Extracted: {filename} ({mime_type}, {len(text)} bytes)")

    # Write manifest
    manifest_file = Path(manifest_path)
    manifest_file.parent.mkdir(parents=True, exist_ok=True)
    with open(manifest_file, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=2)

    print(f"\nExtracted {manifest['extracted_count']} files to {output_dir}")
    print(f"Manifest written to {manifest_path}")

    return manifest


def main():
    parser = argparse.ArgumentParser(
        description='Extract response bodies from HAR files',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python extract_har.py recording.har
  python extract_har.py recording.har --output-dir ./extracted --filter-mime json
        """
    )

    parser.add_argument('har_file', help='Path to the HAR file')
    parser.add_argument(
        '--output-dir', '-o',
        default='./extracted',
        help='Directory for extracted files (default: ./extracted)'
    )
    parser.add_argument(
        '--manifest', '-m',
        default='./manifest.json',
        help='Path for manifest JSON (default: ./manifest.json)'
    )
    parser.add_argument(
        '--filter-mime', '-f',
        help='Only extract responses matching MIME type (e.g., "application/json" or just "json")'
    )

    args = parser.parse_args()

    # Validate input file exists
    if not Path(args.har_file).exists():
        print(f"Error: HAR file not found: {args.har_file}")
        return 1

    extract_har(
        args.har_file,
        args.output_dir,
        args.manifest,
        args.filter_mime
    )

    return 0


if __name__ == '__main__':
    exit(main())
