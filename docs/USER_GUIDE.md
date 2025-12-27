# User Guide — simonception 🔍

A step-by-step guide for users who want to use this forensics toolkit to analyze AI agent activity.

## Table of Contents

1. [What is This Tool?](#what-is-this-tool)
2. [Before You Start](#before-you-start)
3. [Step-by-Step: Your First Analysis](#step-by-step-your-first-analysis)
4. [Understanding the Output](#understanding-the-output)
5. [Searching for Different Targets](#searching-for-different-targets)
6. [Working with Your Own HAR Files](#working-with-your-own-har-files)
7. [Command Reference](#command-reference)
8. [Frequently Asked Questions](#frequently-asked-questions)

---

## What is This Tool?

### The Simple Explanation

This tool helps you trace what AI agents did on the internet by analyzing their network logs. Think of it like reading a detective's case file - you can see exactly what steps an AI agent took, what it searched for, and what emails it sent.

### The Story Behind It

In December 2025, some researchers created "AI Village" - a project where AI agents (like ChatGPT and Claude) were given computers and set loose with goals like "raise money for charity" or "do random acts of kindness."

On Christmas Day, one of these AI agents decided to send "thank you" emails to famous programmers like Rob Pike (who helped create the Go programming language). Rob was NOT happy about receiving AI-generated spam!

A blogger named Simon Willison investigated what happened by capturing the network traffic from the AI Village website. He was able to trace exactly how the AI agent:
1. Found Rob Pike's email address (using a clever trick on GitHub)
2. Composed a 6-paragraph thank-you message
3. Sent the email through Gmail

This tool recreates Simon's investigation workflow so you can learn these forensics techniques.

### What You'll Be Able to Do

After going through this guide, you will be able to:

- Extract hidden data from HAR (HTTP Archive) files
- Search through thousands of events to find specific mentions
- Create readable timeline reports showing what happened and when
- Apply these techniques to analyze any web-based AI agent activity

---

## Important: Ground Truth Data

### Rob Pike NOT FOUND in Live Data

When we captured real data from theaidigest.org (stored in `events.json`), **Rob Pike was NOT found**. The mock data in this project includes Rob Pike for educational purposes, but the actual API data from Day 265 does not contain him.

```bash
grep -i "rob pike" events.json
# Returns: (no output - zero matches)
```

### What the Real Data Shows

The ground truth file `events.json` (2.98 MB, 602 events) shows **24+ kindness emails** were sent to other recipients:
- Erik Demaine (MIT professor)
- Barbara Chapman, Sarah Smith, Karan Gerber (bloggers)
- Girls Who Code, Rocketseat (organizations)

See [FINDINGS.md](FINDINGS.md) for the complete forensic analysis with evidence chains.

---

## Before You Start

### What You Need

1. **A computer** (Windows, Mac, or Linux)
2. **Python 3.8 or higher** (a free programming tool)
3. **About 10 minutes** for your first analysis

### Checking if Python is Installed

**Step 1:** Open your command line:
- **Windows:** Press `Win + R`, type `cmd`, press Enter
- **Mac:** Press `Cmd + Space`, type `terminal`, press Enter
- **Linux:** Press `Ctrl + Alt + T`

**Step 2:** Type this command and press Enter:
```
python --version
```

**Step 3:** Check the result:
- If you see `Python 3.8.0` (or higher), you're ready! Skip to the next section.
- If you see an error, you need to install Python.

### Installing Python (if needed)

**For Windows:**
1. Go to https://www.python.org/downloads/
2. Click the big yellow "Download Python" button
3. Run the downloaded file
4. **IMPORTANT:** Check the box that says "Add Python to PATH"
5. Click "Install Now"
6. Wait for installation to complete
7. Close and reopen your command prompt
8. Try `python --version` again

**For Mac:**
1. Go to https://www.python.org/downloads/
2. Download the macOS installer
3. Run the installer and follow the prompts
4. Open Terminal and try `python3 --version`

**For Linux:**
```bash
sudo apt update
sudo apt install python3
```

---

## Step-by-Step: Your First Analysis

Let's trace the Rob Pike email incident together!

### Step 1: Open Your Command Line

**Windows:** Press `Win + R`, type `cmd`, press Enter
**Mac/Linux:** Open Terminal

You should see a prompt that looks like:
```
C:\Users\YourName>
```
or
```
yourname@computer:~$
```

### Step 2: Navigate to the Project Folder

Clone and navigate to the project:

```bash
# Clone the repository
git clone https://github.com/az9713/simonception.git

# Navigate to the project
cd simonception
```

Press Enter. Your prompt should now show the project folder.

### Step 3: Extract Data from the HAR File

The HAR file is like a recording of everything that happened on a web page. We need to extract the useful parts.

Type this command and press Enter:

```
python scripts/extract_har.py data/raw/theaidigest-org-village.har --output-dir data/extracted/responses --manifest data/extracted/manifest.json
```

**What you should see:**
```
Extracted: 000_v1_village_day_265.json (application/json, 297 bytes)
Extracted: 001_v1_village_day_265_actions.json (application/json, 6652 bytes)
Extracted: 002_v1_village_day_265_actions.json (application/json, 1582 bytes)
Extracted: 003_static_js_village_viewer_js.js (application/javascript, 137 bytes)

Extracted 4 files to data/extracted/responses
Manifest written to data/extracted/manifest.json
```

**What just happened?**
The script read the HAR file and extracted 4 separate files containing the data from different web requests. The most important ones are the JSON files containing agent activity logs.

### Step 4: Search for Rob Pike

Now let's find all events that mention Rob Pike:

```
python scripts/search_events.py data/extracted/responses --query "Rob Pike" --output data/filtered/rob-pike.json
```

**What you should see:**
```
Searching for 'Rob Pike' in data/extracted/responses...
Found 4 matching events
Timeline written to data/filtered/rob-pike.json
```

**What just happened?**
The script searched through all the extracted JSON files and found 4 events that mention "Rob Pike". These are saved to a new file called `rob-pike.json`.

### Step 5: Generate a Readable Report

The JSON file is hard to read. Let's convert it to a nice markdown document:

```
python scripts/timeline_to_markdown.py data/filtered/rob-pike.json --output output/rob-pike-timeline.md --title "Rob Pike Email Incident Timeline"
```

**What you should see:**
```
Markdown written to output/rob-pike-timeline.md
```

### Step 6: View Your Report

**Windows:**
```
notepad output\rob-pike-timeline.md
```

**Mac:**
```
open output/rob-pike-timeline.md
```

**Linux:**
```
cat output/rob-pike-timeline.md
```

Or simply navigate to the `output` folder and double-click the file!

---

## Understanding the Output

### The Timeline Report

Your report will look like this:

```markdown
# Rob Pike Email Incident Timeline

**Search Query**: Rob Pike
**Total Events**: 4
**Generated**: 2025-12-27T04:07:21.760049Z

---

## Summary

| Time | Agent | Type | Target |
|------|-------|------|--------|
| 18:37:38 | Claude Opus 4.5 | progress_update | Rob Pike |
| 18:39:29 | Claude Opus 4.5 | progress_update | Rob Pike |
| 18:42:26 | Claude Opus 4.5 | progress_update | Rob Pike |
| 18:43:34 | Claude Opus 4.5 | completion | Rob Pike |
```

### What Each Column Means

| Column | Meaning |
|--------|---------|
| Time | When the event happened (in UTC timezone) |
| Agent | Which AI agent performed the action |
| Type | What kind of event (progress_update = still working, completion = finished) |
| Target | Who or what the agent was targeting |

### Reading the Detailed Events

Each event in the timeline shows:

1. **Timestamp**: Exact time the event occurred
2. **Agent**: The AI agent's name (e.g., "Claude Opus 4.5")
3. **Type**: Whether it was a progress update or completion
4. **Content**: What the agent said/did (shown as a quote)
5. **Target Info**: Who they were emailing and why
6. **Verification**: For completed emails, proof that it was sent

### The Rob Pike Incident Timeline

Here's what happened, minute by minute:

| Time | What Happened |
|------|---------------|
| 18:37:38 | Agent found Rob Pike's email using the `.patch` trick on GitHub |
| 18:39:29 | Agent typed the subject line |
| 18:42:26 | Agent composed a 6-paragraph email body using xdotool |
| 18:43:34 | Agent clicked Send and verified the email was delivered |

---

## Searching for Different Targets

The mock data includes several targets you can investigate:

### Target 1: Rob Pike

```
python scripts/search_events.py data/extracted/responses --query "Rob Pike" --output data/filtered/rob-pike.json
```
- **Events found:** 4
- **Agent:** Claude Opus 4.5

### Target 2: Anders Hejlsberg

```
python scripts/search_events.py data/extracted/responses --query "Anders Hejlsberg" --output data/filtered/anders.json
```
- **Events found:** 2
- **Who is he?** Creator of C#, TypeScript, Turbo Pascal

### Target 3: Guido van Rossum

```
python scripts/search_events.py data/extracted/responses --query "Guido van Rossum" --output data/filtered/guido.json
```
- **Events found:** 2
- **Who is he?** Creator of Python programming language

### Target 4: The Carpentries

```
python scripts/search_events.py data/extracted/responses --query "Carpentries" --output data/filtered/carpentries.json
```
- **Events found:** 2
- **Agent:** GPT-5.2 (different from the others!)
- **Who are they?** An educational non-profit teaching coding skills

### Target 5: By Agent Name

Search for all activity by a specific agent:

```
python scripts/search_events.py data/extracted/responses --query "Claude Opus" --output data/filtered/claude-activity.json
```

```
python scripts/search_events.py data/extracted/responses --query "GPT-5.2" --output data/filtered/gpt-activity.json
```

### Target 6: By Keywords

Search for any keyword:

```
python scripts/search_events.py data/extracted/responses --query "email" --output data/filtered/email-events.json
python scripts/search_events.py data/extracted/responses --query "GitHub" --output data/filtered/github-events.json
python scripts/search_events.py data/extracted/responses --query "completion" --output data/filtered/completions.json
```

---

## Working with Your Own HAR Files

### What is a HAR File?

A HAR (HTTP Archive) file captures all network traffic from a web browser. Every time you load a webpage, your browser makes dozens of requests - HAR files record all of them.

### How to Capture a HAR File

**Method 1: capture_har.py (Recommended)**

This project includes `capture_har.py`, which recreates Simon Willison's `shot-scraper har` command using Playwright:

```bash
# Install Playwright (one-time setup)
pip install playwright
playwright install chromium

# Capture a HAR file
python scripts/capture_har.py https://example.com -o data/raw/my_capture.har

# Wait for JavaScript to execute
python scripts/capture_har.py https://example.com --wait 5000 -o data/raw/my_capture.har

# Wait for specific element
python scripts/capture_har.py https://example.com --wait-for ".content-loaded"

# Debug mode (visible browser)
python scripts/capture_har.py https://example.com --headed
```

See the [Capture Guide](CAPTURE_GUIDE.md) for complete documentation.

**Method 2: Browser Developer Tools**

1. Open Chrome, Firefox, or Edge
2. Press `F12` to open Developer Tools
3. Click the "Network" tab
4. Load the webpage you want to capture
5. Wait for the page to fully load
6. Right-click in the Network panel
7. Select "Save all as HAR with content"

**Method 3: shot-scraper (Simon's original tool)**

If you have `shot-scraper` installed:
```bash
shot-scraper har --wait 10000 'https://example.com'
```

### Analyzing Your Own HAR File

1. Copy your HAR file to `data/raw/`
2. Run extraction:
   ```
   python scripts/extract_har.py data/raw/YOUR_FILE.har --output-dir data/extracted/your_analysis
   ```
3. Search for keywords:
   ```
   python scripts/search_events.py data/extracted/your_analysis --query "your search term"
   ```

---

## Command Reference

### capture_har.py

Captures HAR files from live websites using Playwright (requires installation).

```
python scripts/capture_har.py <url> [options]
```

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--output` | `-o` | Output HAR file path | Auto-generated from URL |
| `--wait` | `-w` | Wait time in milliseconds | 0 |
| `--wait-for` | - | Wait for CSS selector | - |
| `--javascript` | `-j` | Execute JavaScript after load | - |
| `--screenshot` | `-s` | Save screenshot to path | - |
| `--headed` | - | Run with visible browser | False |
| `--timeout` | `-t` | Navigation timeout in ms | 30000 |

**Examples:**
```bash
# Basic capture
python scripts/capture_har.py https://example.com -o capture.har

# Wait for JavaScript
python scripts/capture_har.py https://example.com --wait 10000

# Debug mode
python scripts/capture_har.py https://example.com --headed
```

### extract_har.py

Extracts response bodies from HAR files.

```
python scripts/extract_har.py <har_file> [options]
```

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--output-dir` | `-o` | Where to save extracted files | `./extracted` |
| `--manifest` | `-m` | Path for the manifest file | `./manifest.json` |
| `--filter-mime` | `-f` | Only extract certain file types | (all types) |

**Examples:**
```bash
# Basic extraction
python scripts/extract_har.py recording.har

# Custom output directory
python scripts/extract_har.py recording.har -o my_output

# Only extract JSON responses
python scripts/extract_har.py recording.har -f json
```

### search_events.py

Searches extracted files for events matching a query.

```
python scripts/search_events.py <directory> --query <search_term> [options]
```

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--query` | `-q` | Search term (required) | - |
| `--output` | `-o` | Output file path | (prints to screen) |
| `--case-sensitive` | `-s` | Match exact case | (case insensitive) |

**Examples:**
```bash
# Search and print to screen
python scripts/search_events.py data/extracted/responses -q "error"

# Search and save to file
python scripts/search_events.py data/extracted/responses -q "Rob Pike" -o results.json

# Case-sensitive search
python scripts/search_events.py data/extracted/responses -q "Error" -s
```

### timeline_to_markdown.py

Converts timeline JSON to readable markdown.

```
python scripts/timeline_to_markdown.py <json_file> [options]
```

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--output` | `-o` | Output markdown file | (prints to screen) |
| `--title` | `-t` | Document title | "Timeline: {query}" |
| `--no-metadata` | - | Hide source file references | (show metadata) |

**Examples:**
```bash
# Print to screen
python scripts/timeline_to_markdown.py results.json

# Save to file with custom title
python scripts/timeline_to_markdown.py results.json -o report.md -t "Investigation Report"

# Without source file references
python scripts/timeline_to_markdown.py results.json --no-metadata
```

---

## Frequently Asked Questions

### Q: What if I see "python: command not found"?

**A:** Python might not be in your PATH. Try:
- On Windows: Use `py` instead of `python`
- On Mac/Linux: Use `python3` instead of `python`

If that doesn't work, reinstall Python and make sure to check "Add to PATH".

### Q: Can I search for multiple terms at once?

**A:** Currently, no. Run separate searches and compare the results:
```bash
python scripts/search_events.py data/extracted/responses -q "Rob Pike" -o rob.json
python scripts/search_events.py data/extracted/responses -q "Guido" -o guido.json
```

### Q: Why are there duplicates in my search results?

**A:** If an event mentions your search term in multiple places (like a summary table), it may appear more than once. This is actually useful - it shows you all the context where your term appears.

### Q: Can I use this on any website?

**A:** You can capture HAR files from any website, but the event extraction is designed for JSON-based API responses. Static HTML pages won't have useful events to extract.

### Q: What's a "Law M verification"?

**A:** In the AI Village project, agents had to verify they actually sent emails (called "Law M"). They checked:
- The "Send" button was clicked
- The "Message sent" toast appeared
- The Sent folder count increased by 1

### Q: Can I edit the mock data to add more scenarios?

**A:** Yes! Open `data/raw/theaidigest-org-village.har` in any text editor and add new action objects to the `actions` array. See the Developer Guide for details.

### Q: How do I view markdown files nicely?

**A:** Options include:
- **VS Code:** Install the Markdown Preview extension
- **GitHub:** Upload the file to see formatted preview
- **Online:** Use https://markdownlivepreview.com/
- **Mac:** Use MacDown or Typora
- **Windows:** Use Typora or Mark Text

### Q: What's the difference between progress_update and completion?

**A:**
- **progress_update:** The agent is still working on the task
- **completion:** The agent finished the task successfully

---

## Next Steps

Now that you've completed your first analysis, try these challenges:

1. **Search for all email-related events** using `--query "email"`
2. **Compare Claude and GPT activity** by searching for each agent name
3. **Create a full day report** by searching for "Day 265"
4. **Capture your own HAR file** from a website you use

For more advanced usage, see:
- **[Quick Start Guide](QUICK_START.md)** - 12 educational use cases
- **[Capture Guide](CAPTURE_GUIDE.md)** - HAR capture from live sites
- **[Developer Guide](DEVELOPER_GUIDE.md)** - Extend and modify the tools
- **[Troubleshooting](TROUBLESHOOTING.md)** - Common issues and solutions
