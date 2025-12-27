#!/usr/bin/env python3
"""
search_events.py - Search extracted JSON files for events matching a query

This script searches through JSON files extracted from HAR archives,
finding events that match a keyword or pattern, and compiles them
into a timeline.

Usage:
    python search_events.py data/extracted/responses \
        --query "Rob Pike" \
        --output data/filtered/rob-pike.json

Part of the Simon Willison forensics workflow recreation.
"""

import argparse
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Generator, Any, List


def deep_search(obj: Any, query: str, case_insensitive: bool = True) -> bool:
    """
    Recursively search through a JSON object for a query string.

    Args:
        obj: JSON object (dict, list, or primitive)
        query: String to search for
        case_insensitive: Whether to ignore case

    Returns:
        True if query is found anywhere in the object
    """
    if case_insensitive:
        query = query.lower()

    if isinstance(obj, str):
        text = obj.lower() if case_insensitive else obj
        return query in text
    elif isinstance(obj, dict):
        for value in obj.values():
            if deep_search(value, query, case_insensitive):
                return True
    elif isinstance(obj, list):
        for item in obj:
            if deep_search(item, query, case_insensitive):
                return True

    return False


def extract_text_content(obj: Any) -> str:
    """Extract all text content from a JSON object for display."""
    if isinstance(obj, str):
        return obj
    elif isinstance(obj, dict):
        # Prioritize 'text' field if present
        if 'text' in obj:
            return obj['text']
        # Otherwise concatenate all string values
        parts = []
        for key, value in obj.items():
            text = extract_text_content(value)
            if text:
                parts.append(text)
        return ' '.join(parts)
    elif isinstance(obj, list):
        return ' '.join(extract_text_content(item) for item in obj if item)
    return ''


def find_events_in_json(data: Any, parent_context: dict = None) -> Generator[dict, None, None]:
    """
    Extract event-like objects from JSON data.

    Looks for objects that have timestamp-like fields and content.
    Passes down parent context (like agent_name) to nested events.
    """
    if parent_context is None:
        parent_context = {}

    if isinstance(data, dict):
        # Build context from this level
        current_context = parent_context.copy()
        if 'agent_name' in data:
            current_context['agent_name'] = data['agent_name']
        if 'agent_id' in data:
            current_context['agent_id'] = data['agent_id']

        # Check nested 'actions' arrays first (common in agent logs)
        # These are the actual events we want
        if 'actions' in data and isinstance(data['actions'], list):
            for action in data['actions']:
                if isinstance(action, dict):
                    # Inject parent context into action
                    enriched_action = action.copy()
                    if 'agent_name' not in enriched_action and 'agent_name' in current_context:
                        enriched_action['_agent_name'] = current_context['agent_name']
                    if 'agent_id' not in enriched_action and 'agent_id' in current_context:
                        enriched_action['_agent_id'] = current_context['agent_id']
                    yield enriched_action
            # Don't recurse further if we found actions
            return

        # Check if this looks like an event (has timestamp and content)
        has_timestamp = any(k in data for k in ['timestamp', 'startedDateTime'])
        has_content = any(k in data for k in ['content', 'text', 'message'])
        has_id = 'id' in data

        if has_timestamp and has_content and has_id:
            yield data

        # Recurse into nested objects
        for key, value in data.items():
            if key != 'actions' and isinstance(value, (dict, list)):
                yield from find_events_in_json(value, current_context)

    elif isinstance(data, list):
        for item in data:
            yield from find_events_in_json(item, parent_context)


def search_events(input_dir: str, query: str,
                  case_insensitive: bool = True) -> List[dict]:
    """
    Search JSON files in a directory for events matching a query.

    Args:
        input_dir: Directory containing JSON files
        query: Search string
        case_insensitive: Whether to ignore case

    Returns:
        List of matching events with source metadata
    """
    input_path = Path(input_dir)
    matches = []

    # Find all JSON files
    json_files = sorted(input_path.glob('*.json'))

    if not json_files:
        print(f"Warning: No JSON files found in {input_dir}")
        return []

    for json_file in json_files:
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            print(f"Warning: Could not parse {json_file}: {e}")
            continue
        except Exception as e:
            print(f"Warning: Could not read {json_file}: {e}")
            continue

        # Find all events in this file
        for event in find_events_in_json(data):
            # Check if this event matches the query
            if deep_search(event, query, case_insensitive):
                matches.append({
                    'source_file': str(json_file.name),
                    'event': event
                })

    return matches


def compile_timeline(matches: List[dict], query: str) -> dict:
    """
    Compile matched events into a sorted timeline.

    Args:
        matches: List of matched events with source metadata
        query: Original search query

    Returns:
        Timeline dict ready for JSON output
    """
    # Sort by timestamp
    def get_timestamp(match):
        event = match['event']
        ts = event.get('timestamp') or event.get('startedDateTime') or ''
        return ts

    sorted_matches = sorted(matches, key=get_timestamp)

    # Build timeline events
    events = []
    for match in sorted_matches:
        event = match['event']
        content = event.get('content', {})

        timeline_event = {
            'id': event.get('id', 'unknown'),
            'timestamp': event.get('timestamp') or event.get('startedDateTime'),
            'agent': (event.get('_agent_name') or event.get('agent_name') or
                      event.get('agent_id') or event.get('_agent_id') or
                      event.get('agent', 'unknown')),
            'type': event.get('type', 'unknown'),
            'source_file': match['source_file'],
        }

        # Include content
        if isinstance(content, dict):
            timeline_event['summary'] = content.get('text', '')[:200] + '...' if len(content.get('text', '')) > 200 else content.get('text', '')
            timeline_event['content'] = content
        else:
            timeline_event['summary'] = str(content)[:200]
            timeline_event['content'] = {'text': str(content)}

        # Include target info if present
        if isinstance(content, dict) and 'target' in content:
            timeline_event['target'] = content['target']

        events.append(timeline_event)

    return {
        'query': query,
        'extracted_at': datetime.utcnow().isoformat() + 'Z',
        'total_matches': len(events),
        'events': events
    }


def main():
    parser = argparse.ArgumentParser(
        description='Search extracted JSON files for events matching a query',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python search_events.py ./extracted --query "Rob Pike"
  python search_events.py ./extracted -q "email" -o filtered.json
  python search_events.py ./extracted -q "completion" --case-sensitive
        """
    )

    parser.add_argument('input_dir', help='Directory containing extracted JSON files')
    parser.add_argument(
        '--query', '-q',
        required=True,
        help='Search term to find in events'
    )
    parser.add_argument(
        '--output', '-o',
        help='Output file for timeline JSON (default: stdout)'
    )
    parser.add_argument(
        '--case-sensitive', '-s',
        action='store_true',
        help='Perform case-sensitive search'
    )
    parser.add_argument(
        '--pretty', '-p',
        action='store_true',
        default=True,
        help='Pretty-print JSON output (default: True)'
    )

    args = parser.parse_args()

    # Validate input directory
    if not Path(args.input_dir).is_dir():
        print(f"Error: Directory not found: {args.input_dir}")
        return 1

    # Search for events
    print(f"Searching for '{args.query}' in {args.input_dir}...")
    matches = search_events(
        args.input_dir,
        args.query,
        case_insensitive=not args.case_sensitive
    )

    print(f"Found {len(matches)} matching events")

    # Compile timeline
    timeline = compile_timeline(matches, args.query)

    # Output
    indent = 2 if args.pretty else None
    json_output = json.dumps(timeline, indent=indent, ensure_ascii=False)

    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(json_output)
        print(f"Timeline written to {args.output}")
    else:
        print(json_output)

    return 0


if __name__ == '__main__':
    exit(main())
