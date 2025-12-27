#!/usr/bin/env python3
"""
timeline_to_markdown.py - Convert JSON timeline to readable markdown

This script takes a JSON timeline (from search_events.py) and converts
it to a human-readable markdown document.

Usage:
    python timeline_to_markdown.py data/filtered/rob-pike.json \
        --output output/rob-pike-timeline.md \
        --title "Rob Pike Email Incident Timeline"

Part of the Simon Willison forensics workflow recreation.
"""

import argparse
import json
from datetime import datetime
from pathlib import Path


def format_timestamp(ts: str) -> str:
    """Format an ISO timestamp to a readable string."""
    if not ts:
        return 'Unknown time'

    try:
        # Handle various ISO formats
        ts = ts.replace('Z', '+00:00')
        if '.' in ts:
            # Handle milliseconds
            ts = ts.split('.')[0] + '+00:00'
        dt = datetime.fromisoformat(ts)
        return dt.strftime('%Y-%m-%d %H:%M:%S UTC')
    except Exception:
        return ts


def format_content(content: dict) -> list:
    """Format event content as markdown lines."""
    lines = []

    # Main text content
    text = content.get('text', '')
    if text:
        # Quote the text
        quoted = '> ' + text.replace('\n', '\n> ')
        lines.append(quoted)
        lines.append('')

    # Target information
    target = content.get('target', {})
    if target:
        if isinstance(target, dict):
            if target.get('name'):
                lines.append(f"**Target**: {target['name']}")
            if target.get('email'):
                lines.append(f"**Email**: `{target['email']}`")
            if target.get('contributions'):
                contribs = ', '.join(target['contributions'])
                lines.append(f"**Contributions**: {contribs}")
        lines.append('')

    # Additional metadata
    skip_keys = {'text', 'target'}
    for key, value in content.items():
        if key in skip_keys:
            continue
        if value and not isinstance(value, (dict, list)):
            key_display = key.replace('_', ' ').title()
            lines.append(f"- **{key_display}**: {value}")

    # Verification info (for completion events)
    verification = content.get('verification', {})
    if verification:
        lines.append('')
        lines.append('**Verification:**')
        for key, value in verification.items():
            key_display = key.replace('_', ' ').title()
            if isinstance(value, bool):
                value = 'Yes' if value else 'No'
            lines.append(f"- {key_display}: {value}")

    return lines


def timeline_to_markdown(input_path: str, title: str = None,
                         include_metadata: bool = True) -> str:
    """
    Convert a JSON timeline to markdown.

    Args:
        input_path: Path to timeline JSON file
        title: Document title (default: derived from query)
        include_metadata: Include source file references

    Returns:
        Markdown string
    """
    with open(input_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    query = data.get('query', 'Unknown')
    events = data.get('events', [])
    extracted_at = data.get('extracted_at', 'Unknown')

    lines = []

    # Title
    doc_title = title or f'Timeline: {query}'
    lines.append(f'# {doc_title}')
    lines.append('')

    # Metadata
    lines.append(f'**Search Query**: {query}')
    lines.append(f'**Total Events**: {len(events)}')
    lines.append(f'**Generated**: {extracted_at}')
    lines.append('')
    lines.append('---')
    lines.append('')

    # Summary table
    if events:
        lines.append('## Summary')
        lines.append('')
        lines.append('| Time | Agent | Type | Target |')
        lines.append('|------|-------|------|--------|')

        for event in events:
            ts = format_timestamp(event.get('timestamp', ''))
            # Just show time portion for table
            time_short = ts.split(' ')[1] if ' ' in ts else ts
            agent = event.get('agent', 'Unknown')
            event_type = event.get('type', 'unknown')
            target_info = event.get('target', {})
            target_name = target_info.get('name', '') if isinstance(target_info, dict) else ''

            lines.append(f'| {time_short} | {agent} | {event_type} | {target_name} |')

        lines.append('')
        lines.append('---')
        lines.append('')

    # Detailed events
    lines.append('## Detailed Timeline')
    lines.append('')

    for event in events:
        timestamp = format_timestamp(event.get('timestamp', ''))
        agent = event.get('agent', 'Unknown')
        event_type = event.get('type', 'unknown')
        event_id = event.get('id', '')

        lines.append(f'### {timestamp}')
        lines.append('')
        lines.append(f'**Agent**: {agent}')
        lines.append(f'**Type**: `{event_type}`')
        if event_id:
            lines.append(f'**Event ID**: `{event_id}`')
        lines.append('')

        # Content
        content = event.get('content', {})
        if content:
            content_lines = format_content(content)
            lines.extend(content_lines)

        if include_metadata:
            source_file = event.get('source_file', '')
            if source_file:
                lines.append('')
                lines.append(f'*Source: {source_file}*')

        lines.append('')
        lines.append('---')
        lines.append('')

    # Footer
    lines.append('')
    lines.append('*Generated by the Simon Willison forensics workflow recreation*')

    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(
        description='Convert JSON timeline to markdown',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python timeline_to_markdown.py timeline.json
  python timeline_to_markdown.py timeline.json -o report.md -t "Investigation Report"
        """
    )

    parser.add_argument('input_file', help='JSON timeline file')
    parser.add_argument(
        '--output', '-o',
        help='Output markdown file (default: stdout)'
    )
    parser.add_argument(
        '--title', '-t',
        help='Document title'
    )
    parser.add_argument(
        '--no-metadata',
        action='store_true',
        help='Exclude source file references'
    )

    args = parser.parse_args()

    # Validate input file
    if not Path(args.input_file).exists():
        print(f"Error: File not found: {args.input_file}")
        return 1

    # Generate markdown
    markdown = timeline_to_markdown(
        args.input_file,
        title=args.title,
        include_metadata=not args.no_metadata
    )

    # Output
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(markdown)
        print(f"Markdown written to {args.output}")
    else:
        print(markdown)

    return 0


if __name__ == '__main__':
    exit(main())
