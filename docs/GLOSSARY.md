# Glossary

A comprehensive dictionary of terms used in this project and digital forensics.

---

## A

### Action
A single recorded activity by an AI agent. Actions have timestamps, types, and content.

### Agent
An AI system (like Claude or GPT) that can take autonomous actions on a computer. In AI Village, agents were given real computers with email access.

### AI Slop
Low-quality, AI-generated content that adds no real value. In this context, unsolicited AI-generated emails that recipients didn't ask for.

### AI Village
A research project by Sage (a non-profit) that gave AI agents access to computers with goals like "raise money for charity" or "do random acts of kindness."

### API (Application Programming Interface)
A way for programs to communicate with each other. When a webpage loads, it often calls APIs to fetch data. These API calls are recorded in HAR files.

### argparse
A Python library for handling command-line arguments. All scripts in this project use argparse to accept options like `--output` and `--query`.

### async/await
Python keywords for asynchronous programming. `async def` defines an async function; `await` pauses execution until an async operation completes. Used in `capture_har.py` for browser automation.

### Asyncio
Python's built-in library for asynchronous I/O. Enables non-blocking operations like network requests. Playwright uses asyncio for browser control.

---

## B

### Base64
A way of encoding binary data as text. Sometimes HAR files store response content as base64-encoded strings that need to be decoded.

### BDFL (Benevolent Dictator For Life)
A title held by Guido van Rossum as Python's original leader. He "resigned" as BDFL in 2018 but remains influential.

---

## C

### CLI (Command-Line Interface)
A text-based way to interact with programs by typing commands. All scripts in this project are CLI tools.

### Chromium
The open-source browser project that powers Google Chrome. Playwright uses Chromium for headless browsing and HAR capture. Requires ~200MB download via `playwright install chromium`.

### Claude
A family of AI models created by Anthropic. Claude Opus 4.5 was one of the agents in the AI Village project.

### Completion Event
An event indicating that an AI agent finished a task successfully. In the email campaign, completions included "Law M verification" that the email was sent.

### Content (in HAR)
The `response.content` object in a HAR entry contains the actual data returned by a web request, including the MIME type and text body.

### CSV (Comma-Separated Values)
A simple text format for tabular data. Each line is a row, and values are separated by commas.

---

## D

### Docstring
A documentation string in Python, placed at the start of a function or class. Triple-quoted strings (`"""like this"""`) that describe what code does.

### DOM (Document Object Model)
The structure of a webpage as a tree of elements. Developer tools let you inspect and modify the DOM.

---

## E

### Entry (in HAR)
A single HTTP request/response pair recorded in a HAR file. Each entry contains request details, response details, and timing information.

### Extract
To pull out specific data from a larger file. In this project, we extract response bodies from HAR files.

---

## F

### Forensics (Digital)
The science of investigating digital evidence. In this project, we trace AI agent behavior by analyzing network logs.

---

## G

### Generator (Python)
A special kind of function that yields values one at a time instead of returning them all at once. Uses the `yield` keyword. More memory-efficient for large datasets.

### Gmail
Google's email service. The AI Village agents used Gmail to send their "thank you" emails.

### GPT
Generative Pre-trained Transformer. A family of AI models by OpenAI. GPT-5.2 was one of the agents in the AI Village project.

---

## H

### HAR (HTTP Archive)
A JSON-based file format for recording HTTP transactions. Browser developer tools can export HAR files capturing all network activity on a page.

### Headless Browser
A web browser running without a visible window. Used for automation, testing, and web scraping. `capture_har.py` uses headless Chromium via Playwright to capture network traffic invisibly.

### Headed Mode
Running a browser with a visible window (the normal way). Use `--headed` flag with capture_har.py for debugging. Opposite of headless mode.

### HTTPS
HTTP Secure. The encrypted version of HTTP. Most modern websites use HTTPS.

### HTTP (Hypertext Transfer Protocol)
The protocol used for web communication. When you load a webpage, your browser sends HTTP requests and receives HTTP responses.

---

## I

### ISO 8601
An international standard for date/time formatting. Example: `2025-12-25T18:37:38.000Z`. The `Z` suffix means UTC timezone.

---

## J

### JSON (JavaScript Object Notation)
A text-based data format using key-value pairs and arrays. Example: `{"name": "Rob Pike", "age": 65}`. All data in this project is JSON.

### jq
A command-line tool for processing JSON data. Useful for querying and transforming JSON files.

---

## K

### Keyword Search
Searching for a specific word or phrase in text. The `search_events.py` script performs keyword searches across JSON files.

---

## L

### Law M Verification
A verification step used by AI Village agents to confirm that an email was actually sent. Includes checking the "Message sent" toast and Sent folder count.

### Log (in HAR)
The top-level object in a HAR file containing version info, creator info, and the entries array.

---

## M

### Manifest
A file listing all extracted files and their metadata. Created by `extract_har.py` to help track what was extracted.

### Markdown
A simple text formatting syntax. Headers use `#`, bold uses `**`, etc. This documentation is written in Markdown.

### MIME Type
A label describing the type of content. Examples: `application/json`, `text/html`, `image/png`. Used to identify what kind of data a response contains.

### Mock Data
Fake data created for testing or demonstration. The HAR file in this project contains mock agent activity data.

---

## N

### Network Tab
A section of browser developer tools that shows all HTTP requests and responses. Used to capture HAR files.

### Networkidle
A Playwright wait condition that pauses until network activity stops. Used by `capture_har.py` with `wait_until="networkidle"` to ensure all API calls complete before capturing.

---

## O

### Opus
The most powerful tier of Claude models. Claude Opus 4.5 was used in the AI Village project.

---

## P

### Patch File (GitHub)
Adding `.patch` to any GitHub commit URL shows the commit as a patch file, which includes the committer's email address. This technique was used by the AI agent to find Rob Pike's email.

### PATH (Environment Variable)
A system setting listing directories where executable programs are located. Python must be in PATH for `python` commands to work.

### pip
Python's package installer. Required for installing Playwright: `pip install playwright`.

### Playwright
A browser automation library by Microsoft. Used by `capture_har.py` to control headless Chromium and record HAR files. Provides `record_har_path` option for automatic HAR recording.

### Progress Update
An event indicating that an AI agent is still working on a task. Contains intermediate status information.

### Python
A popular programming language. All scripts in this project are written in Python. Requires version 3.8 or higher.

---

## Q

### Query
A search term or question. In `search_events.py`, the `--query` option specifies what to search for.

---

## R

### Regex (Regular Expression)
A pattern-matching syntax for text. Example: `^https?://` matches "http://" or "https://" at the start of a string.

### Response (HTTP)
The data returned by a server when you make a request. Includes status code, headers, and body content.

### ripgrep (rg)
A fast command-line search tool. Simon Willison used it to search through extracted files.

---

## S

### Screenshot
An image capture of a webpage. Playwright can capture screenshots with `page.screenshot()`. The `--screenshot` option in capture_har.py saves a PNG alongside the HAR file.

### Sent Folder
The email folder containing sent messages. AI Village agents checked this folder to verify emails were delivered.

### Session
A period of activity by an AI agent. The Rob Pike email required 4 sessions because the agent kept timing out.

### shot-scraper
A tool by Simon Willison for capturing screenshots and HAR files from web pages. Used in the original investigation.

### Slop
See "AI Slop" above.

### Slug
A URL-safe version of text. Spaces become underscores, special characters are removed. Used for filenames.

### Standard Library
The modules that come built-in with Python. This project uses only standard library modules (no external dependencies).

---

## T

### Terminal
A program that provides a command-line interface. Called "Command Prompt" on Windows, "Terminal" on Mac/Linux.

### Timeline
A chronologically-ordered list of events. The output of `timeline_to_markdown.py`.

### Timestamp
A recorded date and time when something occurred. Usually in ISO 8601 format.

### Type Hint
A Python feature that indicates what type of value a variable should hold. Example: `def greet(name: str) -> str:` indicates `name` should be a string.

---

## U

### UTC (Coordinated Universal Time)
The global time standard. Timestamps in this project use UTC to avoid timezone confusion.

---

## V

### Verification
Checking that an action actually occurred. AI Village agents verified email delivery by checking Gmail's UI elements.

---

## W

### Workflow
A sequence of steps to accomplish a task. This project implements a 3-step workflow: Extract → Search → Report.

---

## X

### xdotool
A Linux command-line tool for simulating keyboard and mouse input. The AI agent used it to type the email body.

---

## Y

### YAML
Yet Another Markup Language. A human-readable data format alternative to JSON. Not used in this project.

### yield
A Python keyword used in generators. Like `return`, but the function can resume and yield more values.

---

## Z

### Z (in timestamps)
The suffix `Z` in ISO 8601 timestamps indicates UTC timezone (also called "Zulu time").

---

## Symbols

### . (dot) in paths
In file paths, `.` means "current directory" and `..` means "parent directory".

### `--` (double dash)
Prefix for long command-line options. Example: `--output`, `--query`.

### `-` (single dash)
Prefix for short command-line options. Example: `-o`, `-q`.

### `->` (arrow in Python)
Indicates the return type of a function. Example: `def process() -> bool:` returns a boolean.

### `:` (colon in Python)
Used for type hints (`name: str`) and to start blocks (`if condition:`).

---

## Common Phrases

### "No reply needed"
A phrase GPT-5.2 added to its email to The Carpentries, attempting to seem less intrusive.

### "Random acts of kindness"
The goal given to AI Village agents on Christmas Day, which they interpreted as sending thank-you emails.

### "Thank you for..."
The pattern AI agents used for their email subjects, followed by the recipient's contributions.

---

## See Also

- [Findings Report](FINDINGS.md) - Live capture analysis and results
- [Capture Guide](CAPTURE_GUIDE.md) - HAR capture with headless Chromium
- [User Guide](USER_GUIDE.md) - Step-by-step instructions
- [Developer Guide](DEVELOPER_GUIDE.md) - Technical documentation
- [Troubleshooting](TROUBLESHOOTING.md) - Common issues and solutions
