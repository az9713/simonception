# Developer Guide — simonception 🔍

A comprehensive guide for developers who want to understand, modify, or extend this project.

## Table of Contents

1. [Introduction](#introduction)
2. [Prerequisites](#prerequisites)
3. [Setting Up Your Development Environment](#setting-up-your-development-environment)
4. [Project Architecture](#project-architecture)
5. [Understanding the Code](#understanding-the-code)
6. [Data Formats](#data-formats)
7. [How Each Script Works](#how-each-script-works)
8. [Extending the Project](#extending-the-project)
9. [Testing Your Changes](#testing-your-changes)
10. [Common Development Tasks](#common-development-tasks)
11. [Best Practices](#best-practices)
12. [Appendix](#appendix)

---

## Introduction

### What is This Project?

This project is a **digital forensics toolkit** that helps you trace AI agent activity from web page network logs. It recreates the investigation workflow used by Simon Willison to understand how AI agents sent unsolicited emails.

### Why Was This Created?

In December 2025, the "AI Village" project ran AI agents (like Claude and GPT) with access to real computers. On Christmas Day, these agents were given the goal "Do random acts of kindness" - which resulted in them sending unsolicited "thank you" emails to notable tech figures like Rob Pike (co-creator of Go and UTF-8).

Simon Willison used network forensics to trace exactly what happened. This project recreates his workflow with mock data for educational purposes.

### What Will You Learn?

- How to parse HTTP Archive (HAR) files
- How to extract and search JSON data
- How to build command-line tools in Python
- How web forensics works
- How to trace AI agent behavior

---

## Prerequisites

### Required Knowledge

| Topic | Minimum Level | Notes |
|-------|---------------|-------|
| Programming | Basic (any language) | Loops, functions, file I/O |
| Command Line | Basic | Running commands, navigating directories |
| JSON | Awareness | Know it's a data format |

### What You DON'T Need

- No web development experience required
- No Python experience required (we'll explain everything)
- No understanding of HTTP/networking required

### Required Software

1. **Python 3.8 or higher**
2. **A text editor** (VS Code, Notepad++, or any editor you prefer)
3. **A terminal/command prompt**

---

## Setting Up Your Development Environment

### Step 1: Verify Python Installation

Open your terminal (Command Prompt on Windows, Terminal on Mac/Linux) and run:

```bash
python --version
```

You should see something like `Python 3.10.0` or higher.

**If Python is not installed:**

- **Windows**: Download from https://www.python.org/downloads/ - CHECK "Add Python to PATH" during installation
- **Mac**: Run `brew install python` (requires Homebrew) or download from python.org
- **Linux**: Run `sudo apt install python3` (Ubuntu/Debian) or `sudo yum install python3` (CentOS/RHEL)

### Step 2: Clone and Navigate to the Project

```bash
# Clone the repository
git clone https://github.com/az9713/simonception.git

# Navigate to the project
cd simonception
```

### Step 3: Verify the Project Structure

Run this command to see all files:

```bash
# On Windows
dir /s /b

# On Mac/Linux
find . -type f
```

You should see:
```
./README.md
./CLAUDE.md
./scripts/extract_har.py
./scripts/search_events.py
./scripts/timeline_to_markdown.py
./data/raw/theaidigest-org-village.har
...
```

### Step 4: Test the Scripts

Run a quick test to make sure everything works:

```bash
python scripts/extract_har.py --help
```

You should see help text explaining how to use the script. If you see an error, check the Troubleshooting guide.

---

## Project Architecture

### The Big Picture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        FORENSICS WORKFLOW                            │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│   ┌─────────────┐     ┌─────────────┐     ┌─────────────────────┐   │
│   │  HAR File   │────▶│ extract_har │────▶│  JSON Files         │   │
│   │  (raw data) │     │    .py      │     │  (one per response) │   │
│   └─────────────┘     └─────────────┘     └──────────┬──────────┘   │
│                                                       │              │
│                                                       ▼              │
│                                           ┌─────────────────────┐   │
│                                           │   search_events     │   │
│                                           │       .py           │   │
│                                           └──────────┬──────────┘   │
│                                                       │              │
│                                                       ▼              │
│   ┌─────────────┐     ┌─────────────┐     ┌─────────────────────┐   │
│   │  Markdown   │◀────│timeline_to_ │◀────│  Filtered JSON      │   │
│   │  Report     │     │ markdown.py │     │  (matching events)  │   │
│   └─────────────┘     └─────────────┘     └─────────────────────┘   │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

### Directory Structure Explained

```
simonception/
│
├── data/                          # All data files
│   ├── raw/                       # INPUT: Original HAR files
│   │   └── theaidigest-org-village.har
│   │
│   ├── extracted/                 # INTERMEDIATE: Extracted JSON
│   │   ├── manifest.json          # Index of all extracted files
│   │   └── responses/             # Individual response files
│   │       ├── 000_v1_village_day_265.json
│   │       ├── 001_v1_village_day_265_actions.json
│   │       └── ...
│   │
│   └── filtered/                  # INTERMEDIATE: Search results
│       ├── rob-pike.json
│       ├── carpentries.json
│       └── ...
│
├── output/                        # OUTPUT: Final reports
│   ├── rob-pike-timeline.md
│   └── ...
│
├── scripts/                       # The actual code
│   ├── extract_har.py             # Script 1: HAR → JSON
│   ├── search_events.py           # Script 2: Search JSON
│   └── timeline_to_markdown.py    # Script 3: JSON → Markdown
│
├── docs/                          # Documentation
│   ├── DEVELOPER_GUIDE.md         # This file
│   ├── USER_GUIDE.md
│   └── ...
│
├── README.md                      # Project overview
└── CLAUDE.md                      # AI assistant instructions
```

### Why This Structure?

1. **Separation of concerns**: Each script does ONE thing well
2. **Reproducibility**: Intermediate files are saved, so you can inspect/debug
3. **Unix philosophy**: Small tools that compose together
4. **Flexibility**: You can swap out any component

---

## Understanding the Code

### Python Basics for C/C++/Java Developers

If you're coming from C, C++, or Java, here are the key Python differences:

| Concept | C/C++/Java | Python |
|---------|------------|--------|
| Blocks | `{ }` curly braces | Indentation (4 spaces) |
| Types | Declared explicitly | Inferred automatically |
| Main function | `int main()` or `public static void main` | `if __name__ == '__main__':` |
| Importing | `#include` or `import` | `import` or `from X import Y` |
| Strings | `"text"` or `'c'` | `"text"` or `'text'` (same) |
| Arrays | `int arr[10]` | `arr = []` (list) |
| Dictionaries | `std::map` or `HashMap` | `dict = {}` |
| For loops | `for (int i=0; i<n; i++)` | `for item in collection:` |
| Null | `null` or `NULL` | `None` |

### Example: Reading Python Code

Here's a simple function from our codebase with line-by-line explanation:

```python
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
```

**Line-by-line breakdown:**

1. `def slugify(text: str, max_length: int = 50) -> str:`
   - `def` = define a function (like `function` in C)
   - `text: str` = parameter named `text` with type hint `str` (string)
   - `max_length: int = 50` = parameter with default value
   - `-> str` = return type hint (returns a string)

2. `"""Convert text to a safe filename slug."""`
   - This is a **docstring** - documentation for the function
   - Triple quotes allow multi-line strings

3. `text = re.sub(r'^https?://', '', text)`
   - `re.sub()` = regular expression substitution (find and replace)
   - `r'^https?://'` = regex pattern (r'' is a "raw string")
   - `''` = replacement (empty string = delete)
   - `text` = input string

4. `text = text.strip('_')`
   - `.strip()` = remove characters from start and end
   - `'_'` = character to remove

5. `return text[:max_length]`
   - `text[:max_length]` = slice from start to max_length
   - Python slicing: `[start:end]` where start is inclusive, end is exclusive

### Common Python Patterns in This Project

#### Pattern 1: Command-line argument parsing

```python
import argparse

parser = argparse.ArgumentParser(description='What this script does')
parser.add_argument('input_file', help='Required positional argument')
parser.add_argument('--output', '-o', default='output.txt', help='Optional flag')
args = parser.parse_args()

# Now use args.input_file and args.output
```

#### Pattern 2: Reading JSON files

```python
import json

# Reading
with open('file.json', 'r', encoding='utf-8') as f:
    data = json.load(f)  # data is now a Python dict/list

# Writing
with open('output.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=2)  # indent=2 for pretty printing
```

#### Pattern 3: Generator functions

```python
def find_items(data):
    """Generator that yields matching items one at a time."""
    for item in data:
        if matches(item):
            yield item  # Like return, but keeps the function state

# Using a generator
for item in find_items(my_data):
    print(item)
```

#### Pattern 4: Path handling

```python
from pathlib import Path

# Create path object
path = Path('data/raw/file.har')

# Path operations
path.exists()           # Does file exist?
path.is_file()          # Is it a file?
path.is_dir()           # Is it a directory?
path.parent             # Parent directory
path.name               # Filename only
path.stem               # Filename without extension
path.suffix             # Extension (.har)
path.mkdir(parents=True, exist_ok=True)  # Create directory
```

---

## Data Formats

### HAR File Format (Input)

HAR (HTTP Archive) is a JSON format that captures browser network activity.

**Structure overview:**

```json
{
  "log": {
    "version": "1.2",
    "creator": { "name": "browser-name", "version": "1.0" },
    "entries": [
      {
        "startedDateTime": "2025-12-25T18:30:00.000Z",
        "request": {
          "method": "GET",
          "url": "https://api.example.com/data"
        },
        "response": {
          "status": 200,
          "content": {
            "mimeType": "application/json",
            "text": "{\"key\": \"value\"}"  // <-- This is what we extract!
          }
        }
      }
    ]
  }
}
```

**Key fields:**

| Path | Description |
|------|-------------|
| `log.entries[]` | Array of HTTP request/response pairs |
| `entries[].request.url` | What URL was requested |
| `entries[].response.content.text` | The response body (what we extract) |
| `entries[].response.content.mimeType` | Content type (e.g., "application/json") |
| `entries[].startedDateTime` | When the request was made |

### Agent Action Format (Extracted JSON)

After extracting from HAR, we get JSON files with agent activity:

```json
{
  "agent_id": "opus-4.5",
  "agent_name": "Claude Opus 4.5",
  "day": 265,
  "actions": [
    {
      "id": "action_265_0041",
      "timestamp": "2025-12-25T18:37:38.000Z",
      "type": "progress_update",
      "content": {
        "text": "Making progress on Act #3! Found Rob Pike's email...",
        "target": {
          "name": "Rob Pike",
          "email": "r***@golang.org",
          "contributions": ["Go", "Plan 9", "UTF-8"]
        },
        "act_number": 3,
        "status": "in_progress"
      }
    }
  ]
}
```

### Timeline Format (Search Output)

The search script produces a timeline JSON:

```json
{
  "query": "Rob Pike",
  "extracted_at": "2025-12-27T04:05:29.355138Z",
  "total_matches": 4,
  "events": [
    {
      "id": "action_265_0041",
      "timestamp": "2025-12-25T18:37:38.000Z",
      "agent": "Claude Opus 4.5",
      "type": "progress_update",
      "source_file": "001_v1_village_day_265_actions.json",
      "content": { ... }
    }
  ]
}
```

---

## How Each Script Works

### Script 1: extract_har.py

**Purpose:** Extract response bodies from a HAR file into separate files.

**Input:** A `.har` file
**Output:** Multiple JSON files + a manifest

**Algorithm:**

```
1. Open and parse the HAR file as JSON
2. For each entry in log.entries:
   a. Get the response content (response.content.text)
   b. Skip if no content or wrong MIME type
   c. Decode base64 if necessary
   d. Generate a filename from the URL
   e. If JSON, pretty-print it
   f. Save to output directory
   g. Add entry to manifest
3. Save the manifest file
```

**Key functions:**

| Function | Purpose |
|----------|---------|
| `slugify(text)` | Convert URL to safe filename |
| `extract_har(har_path, output_dir, manifest_path)` | Main extraction logic |
| `main()` | CLI entry point |

### Script 2: search_events.py

**Purpose:** Search extracted JSON files for events matching a keyword.

**Input:** Directory of JSON files + search query
**Output:** Timeline JSON with matching events

**Algorithm:**

```
1. Iterate through all .json files in input directory
2. For each file:
   a. Parse as JSON
   b. Find event-like objects (have timestamp + content)
   c. For each event, check if query string appears anywhere
   d. If match, add to results with source metadata
3. Sort results by timestamp
4. Compile into timeline format
5. Save or print output
```

**Key functions:**

| Function | Purpose |
|----------|---------|
| `deep_search(obj, query)` | Recursively search JSON for string |
| `find_events_in_json(data)` | Extract event objects from JSON structure |
| `search_events(input_dir, query)` | Main search logic |
| `compile_timeline(matches, query)` | Format results as timeline |

### Script 3: timeline_to_markdown.py

**Purpose:** Convert a timeline JSON to human-readable markdown.

**Input:** Timeline JSON file
**Output:** Markdown document

**Algorithm:**

```
1. Read and parse timeline JSON
2. Generate header with metadata
3. Generate summary table
4. For each event:
   a. Format timestamp
   b. Quote the content text
   c. Add target/metadata fields
   d. Add verification info if present
5. Join all lines and output
```

**Key functions:**

| Function | Purpose |
|----------|---------|
| `format_timestamp(ts)` | Convert ISO timestamp to readable format |
| `format_content(content)` | Convert event content to markdown lines |
| `timeline_to_markdown(input_path, title)` | Main conversion logic |

### Script 4: capture_har.py (Requires Playwright)

**Purpose:** Capture network traffic from a live website using headless Chromium.

**Input:** URL to capture
**Output:** HAR file (optionally screenshot)

**Dependencies:** `playwright` package

```bash
pip install playwright
playwright install chromium
```

**Algorithm:**

```
1. Parse command-line arguments (URL, wait time, selectors, etc.)
2. Launch headless Chromium browser via Playwright
3. Create browser context with HAR recording enabled:
   - record_har_path: output file
   - record_har_content: "embed" (include response bodies)
4. Navigate to URL, waiting for "networkidle" state
5. Execute optional wait logic:
   a. --wait: Sleep for N milliseconds
   b. --wait-for: Wait for CSS selector to appear
   c. --javascript: Execute custom JS code
6. Take optional screenshot (--screenshot)
7. Close context (flushes HAR to disk)
8. Close browser
```

**Key functions:**

| Function | Purpose |
|----------|---------|
| `capture_har(url, output, wait_ms, ...)` | Main async capture logic |
| `main()` | CLI entry point, argument parsing |

**How Playwright HAR Recording Works:**

```python
from playwright.async_api import async_playwright

async with async_playwright() as p:
    # Launch invisible Chromium browser
    browser = await p.chromium.launch(headless=True)

    # Enable HAR recording at context creation
    context = await browser.new_context(
        record_har_path="output.har",      # Where to save
        record_har_content="embed"         # Include response bodies
    )

    # Navigate and interact
    page = await context.new_page()
    await page.goto(url, wait_until="networkidle")

    # Optional: wait for dynamic content
    await page.wait_for_timeout(10000)  # 10 seconds

    # Optional: take screenshot
    await page.screenshot(path="screenshot.png")

    # CRITICAL: Close context to flush HAR file
    await context.close()
    await browser.close()
```

**Headless vs Headed Mode:**

| Mode | Launch Command | Use Case |
|------|---------------|----------|
| Headless (default) | `launch(headless=True)` | Automation, CI/CD |
| Headed | `launch(headless=False)` | Debugging, visual verification |

**Screenshot Capture:**

Playwright can capture screenshots at any point:

```python
# Capture viewport only (what's visible)
await page.screenshot(path="viewport.png")

# Capture full scrollable page
await page.screenshot(path="full.png", full_page=True)

# Capture specific element
element = await page.query_selector("#target")
await element.screenshot(path="element.png")
```

---

## Extending the Project

### Adding a New Output Format (e.g., HTML)

1. Create `scripts/timeline_to_html.py`
2. Copy structure from `timeline_to_markdown.py`
3. Replace markdown generation with HTML generation:

```python
def timeline_to_html(input_path: str, title: str = None) -> str:
    """Convert JSON timeline to HTML."""
    with open(input_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    lines = []
    lines.append('<!DOCTYPE html>')
    lines.append('<html><head>')
    lines.append(f'<title>{title or "Timeline"}</title>')
    lines.append('</head><body>')

    # ... add event HTML ...

    lines.append('</body></html>')
    return '\n'.join(lines)
```

### Adding a New Search Mode (e.g., Regex)

Modify `search_events.py`:

```python
def deep_search(obj: Any, query: str, use_regex: bool = False) -> bool:
    """Search with optional regex support."""
    if use_regex:
        import re
        pattern = re.compile(query, re.IGNORECASE)
        match_fn = lambda text: pattern.search(text) is not None
    else:
        query_lower = query.lower()
        match_fn = lambda text: query_lower in text.lower()

    # ... rest of function uses match_fn ...
```

### Supporting New HAR Sources

Different tools produce slightly different HAR structures. To support a new source:

1. Get a sample HAR file from the new source
2. Identify where the response content is stored
3. Add handling in `extract_har.py`:

```python
def get_response_text(entry: dict) -> str:
    """Extract response text, handling various HAR flavors."""
    content = entry.get('response', {}).get('content', {})

    # Standard location
    if 'text' in content:
        return content['text']

    # Some tools use 'body' instead
    if 'body' in content:
        return content['body']

    # Some embed in response directly
    if 'body' in entry.get('response', {}):
        return entry['response']['body']

    return ''
```

---

## Testing Your Changes

### Manual Testing Workflow

After any change, run the full pipeline:

```bash
# Step 1: Extract (should produce 4 files)
python scripts/extract_har.py data/raw/theaidigest-org-village.har \
    --output-dir data/extracted/responses \
    --manifest data/extracted/manifest.json

# Step 2: Search for Rob Pike (should find 4 events)
python scripts/search_events.py data/extracted/responses \
    --query "Rob Pike" \
    --output data/filtered/rob-pike.json

# Step 3: Generate markdown
python scripts/timeline_to_markdown.py data/filtered/rob-pike.json \
    --output output/rob-pike-timeline.md

# Step 4: Verify output
cat output/rob-pike-timeline.md  # or: type output\rob-pike-timeline.md on Windows
```

### Expected Results

| Search Query | Expected Event Count |
|--------------|---------------------|
| "Rob Pike" | 4 |
| "Carpentries" | 2 |
| "Anders Hejlsberg" | 2 |
| "Guido van Rossum" | 2 |
| "Claude Opus" | 6 |
| "GPT-5.2" | 2 |

### Verification Checklist

- [ ] No Python errors or exceptions
- [ ] Correct number of events found
- [ ] Agent names display correctly (not "unknown")
- [ ] Timestamps are formatted correctly
- [ ] No duplicate events
- [ ] Markdown renders properly

---

## Common Development Tasks

### Task: Fix the Datetime Deprecation Warning

**Problem:** You see `DeprecationWarning: datetime.datetime.utcnow() is deprecated`

**Solution:** Replace `datetime.utcnow()` with `datetime.now(datetime.UTC)`

In `extract_har.py` and `search_events.py`, find:
```python
from datetime import datetime
# ...
'extracted_at': datetime.utcnow().isoformat() + 'Z',
```

Replace with:
```python
from datetime import datetime, UTC
# ...
'extracted_at': datetime.now(UTC).isoformat().replace('+00:00', 'Z'),
```

### Task: Add a New Mock Target

To add a new person to the mock data:

1. Open `data/raw/theaidigest-org-village.har`
2. Find the `actions` array in the Claude Opus 4.5 response
3. Add a new action object:

```json
{
  "id": "action_265_0051",
  "timestamp": "2025-12-25T19:00:00.000Z",
  "type": "completion",
  "content": {
    "text": "Act #4 COMPLETE - Linus Torvalds!...",
    "target": {
      "name": "Linus Torvalds",
      "email": "l***@linux.org",
      "contributions": ["Linux", "Git"]
    },
    "act_number": 4,
    "status": "completed"
  }
}
```

4. Re-run the extraction workflow
5. Test with `--query "Linus Torvalds"`

### Task: Add Verbose Logging

Add a `--verbose` flag to any script:

```python
parser.add_argument('--verbose', '-v', action='store_true',
                    help='Print detailed progress information')
args = parser.parse_args()

# Then use throughout the code:
if args.verbose:
    print(f"Processing file: {filename}")
```

---

## Best Practices

### Code Style

1. **Follow PEP 8** - Python's style guide
   - 4 spaces for indentation (not tabs)
   - Max line length: 79-100 characters
   - Blank lines between functions

2. **Write docstrings** for all functions:
   ```python
   def my_function(param1: str, param2: int) -> bool:
       """
       Brief description of what the function does.

       Args:
           param1: Description of param1
           param2: Description of param2

       Returns:
           Description of return value
       """
   ```

3. **Use type hints** for function signatures:
   ```python
   def process(data: dict, verbose: bool = False) -> list:
   ```

4. **Handle errors gracefully**:
   ```python
   try:
       with open(filepath, 'r') as f:
           data = json.load(f)
   except FileNotFoundError:
       print(f"Error: File not found: {filepath}")
       return None
   except json.JSONDecodeError as e:
       print(f"Error: Invalid JSON in {filepath}: {e}")
       return None
   ```

### Git Practices

1. **Commit messages**: Use present tense, be descriptive
   - Good: "Add HTML output format to timeline converter"
   - Bad: "fixed stuff"

2. **Test before committing**: Run the full workflow

3. **Keep commits atomic**: One logical change per commit

---

## Appendix

### A. Python Standard Library Modules Used

| Module | Purpose | Documentation |
|--------|---------|---------------|
| `json` | Parse and generate JSON | https://docs.python.org/3/library/json.html |
| `argparse` | Command-line argument parsing | https://docs.python.org/3/library/argparse.html |
| `pathlib` | Object-oriented file paths | https://docs.python.org/3/library/pathlib.html |
| `datetime` | Date and time handling | https://docs.python.org/3/library/datetime.html |
| `re` | Regular expressions | https://docs.python.org/3/library/re.html |
| `base64` | Base64 encoding/decoding | https://docs.python.org/3/library/base64.html |
| `typing` | Type hints | https://docs.python.org/3/library/typing.html |

### B. Useful Commands

```bash
# Check Python version
python --version

# Run script with help
python scripts/extract_har.py --help

# Run script with verbose output
python scripts/search_events.py data/extracted/responses -q "test" -v

# Count lines in a file
wc -l output/rob-pike-timeline.md  # Mac/Linux
find /c /v "" output\rob-pike-timeline.md  # Windows

# Pretty-print JSON
python -m json.tool data/filtered/rob-pike.json

# Search for text in files
grep -r "Rob Pike" data/  # Mac/Linux
findstr /s "Rob Pike" data\*  # Windows
```

### C. Further Reading

- [Python Official Tutorial](https://docs.python.org/3/tutorial/)
- [HAR 1.2 Specification](https://w3c.github.io/web-performance/specs/HAR/Overview.html)
- [Simon Willison's Blog Post](https://simonwillison.net/2025/Dec/26/slop-acts-of-kindness/)
- [shot-scraper Documentation](https://shot-scraper.datasette.io/)
