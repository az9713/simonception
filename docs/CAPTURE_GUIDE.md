# HAR Capture Guide

A comprehensive guide to capturing HAR files from live websites using `capture_har.py`.

---

## Table of Contents

1. [What is HAR Capture?](#what-is-har-capture)
2. [Why Use a Browser at All?](#why-use-a-browser-at-all)
3. [Prerequisites](#prerequisites)
4. [Installation](#installation)
5. [Basic Usage](#basic-usage)
6. [Advanced Options](#advanced-options)
7. [Real-World Examples](#real-world-examples)
8. [Complete Workflow](#complete-workflow)
9. [Troubleshooting](#troubleshooting)
10. [How It Works](#how-it-works)

---

## What is HAR Capture?

### The Problem

To analyze what AI agents or web applications are doing, you need to capture their network traffic. This includes:
- API calls being made
- Data being sent and received
- The sequence and timing of requests

### The Solution

`capture_har.py` uses Playwright to:
1. Launch a real Chromium browser
2. Navigate to a URL
3. Wait for JavaScript to execute
4. Record ALL network traffic
5. Save it as a HAR (HTTP Archive) file

This recreates the functionality of Simon Willison's `shot-scraper har` command.

### What You Get

A HAR file contains every HTTP request and response, including:
- Request URLs, methods, and headers
- Response status codes and headers
- **Response bodies** (the actual data!)
- Timing information

---

## Why Use a Browser at All?

### The Problem: JavaScript-Driven Websites

Modern websites like theaidigest.org/village are **Single Page Applications (SPAs)**. They don't serve data directly in HTML - instead, JavaScript fetches data from APIs after the page loads.

```
What happens when you load theaidigest.org/village?day=265:

1. Browser requests the URL
2. Server returns nearly empty HTML + JavaScript code
3. JavaScript executes in browser
4. JavaScript calls: /village/api/events?villageId=...&day=265
5. Server returns JSON data (the events)
6. JavaScript renders data into the page
```

### Why curl Doesn't Work

```bash
# This does NOT work:
curl "https://theaidigest.org/village?day=265"
# Returns: Empty HTML shell with <script> tags, NO event data

# The API endpoint might work directly, but you'd need to know:
# - The exact URL (not documented)
# - Required cookies/headers
# - Authentication tokens
# - Query parameters
```

The JSON data isn't in the HTML response - it's fetched **dynamically by JavaScript** after the page loads. Without executing that JavaScript, you can't trigger the API calls.

### What Headless Chromium Does

```
┌─────────────────────────────────────────────────────────────────┐
│  Headless Chromium (invisible browser)                          │
│                                                                  │
│  1. Loads the page HTML                                         │
│  2. Executes JavaScript (like a real browser)                   │
│  3. JavaScript automatically makes API calls                    │
│  4. Playwright records ALL network traffic → HAR file           │
│  5. HAR contains the JSON responses from those API calls        │
└─────────────────────────────────────────────────────────────────┘
```

**Headless** = real browser engine, but no visible window (runs in background)

### Simon Willison's Workflow

```bash
# shot-scraper uses Playwright + headless Chromium internally
shot-scraper har --wait 10000 'https://theaidigest.org/village?day=265'
```

The `--wait 10000` (10 seconds) gives JavaScript time to:
- Initialize the application
- Make all API calls
- Receive all responses

Then the HAR file contains those API responses with the JSON event data.

### Comparison

| Approach | JavaScript Executes? | API Calls Made? | JSON Data Captured? |
|----------|---------------------|-----------------|---------------------|
| `curl` | No | No | **No** |
| `wget` | No | No | **No** |
| `requests` (Python) | No | No | **No** |
| **Headless Browser** | Yes | Yes | **Yes** |

### Key Insight

The browser is the **trigger** that causes the API calls to happen. The website's JavaScript knows how to call its own APIs (with correct URLs, headers, authentication). We just need to:

1. Let the browser execute that JavaScript
2. Record the network traffic it generates

This is why Simon needed `shot-scraper` (which uses Playwright/headless Chromium) instead of simpler tools like curl.

---

## Prerequisites

### Required Software

| Software | Version | Purpose |
|----------|---------|---------|
| Python | 3.8+ | Runtime environment |
| pip | Latest | Package installer |
| ~500MB disk space | - | For Chromium browser |

### Supported Platforms

- Windows 10/11
- macOS 10.15+
- Ubuntu 20.04+
- Other Linux distributions (may require additional dependencies)

---

## Installation

### Step 1: Install Playwright

```bash
pip install playwright
```

### Step 2: Install Chromium Browser

Playwright needs its own browser binaries:

```bash
playwright install chromium
```

This downloads a Chromium browser (~200MB) specifically for Playwright.

### Step 3: Verify Installation

```bash
python scripts/capture_har.py --help
```

You should see the help message with all available options.

### Troubleshooting Installation

**Error: "playwright install" fails on Linux**

Install system dependencies first:
```bash
# Ubuntu/Debian
sudo apt-get install libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 \
    libdrm2 libxkbcommon0 libxcomposite1 libxdamage1 libxfixes3 \
    libxrandr2 libgbm1 libpango-1.0-0 libcairo2 libasound2

# Then retry
playwright install chromium
```

**Error: "No module named playwright"**

Make sure you installed playwright in the right Python environment:
```bash
# Check which Python you're using
which python  # or: where python (Windows)

# Install for that Python
python -m pip install playwright
```

---

## Basic Usage

### Simplest Capture

```bash
python scripts/capture_har.py https://example.com
```

This creates `example_com.har` in the current directory.

### Specify Output File

```bash
python scripts/capture_har.py https://example.com -o my_capture.har
```

### Specify Output Directory

```bash
python scripts/capture_har.py https://example.com -o data/raw/my_capture.har
```

The directory will be created if it doesn't exist.

---

## Advanced Options

### Wait for JavaScript

Many modern websites load data via JavaScript after the initial page load. Use `--wait` to give JavaScript time to execute:

```bash
# Wait 5 seconds (5000 milliseconds)
python scripts/capture_har.py https://example.com --wait 5000

# Wait 10 seconds for a complex SPA
python scripts/capture_har.py https://theaidigest.org/village?day=265 --wait 10000
```

### Wait for Specific Element

Instead of a fixed time, wait for a specific element to appear:

```bash
# Wait for an element with class "loaded"
python scripts/capture_har.py https://example.com --wait-for ".loaded"

# Wait for element with ID
python scripts/capture_har.py https://example.com --wait-for "#content-ready"

# Wait for data attribute
python scripts/capture_har.py https://example.com --wait-for "[data-loaded='true']"
```

### Execute JavaScript

Run custom JavaScript after the page loads:

```bash
# Scroll to bottom (trigger lazy loading)
python scripts/capture_har.py https://example.com \
    --javascript "window.scrollTo(0, document.body.scrollHeight)"

# Click a button
python scripts/capture_har.py https://example.com \
    --javascript "document.querySelector('.load-more').click()"

# Trigger an action and wait
python scripts/capture_har.py https://example.com \
    --javascript "loadAllData()" \
    --wait 3000
```

### Take Screenshot

Capture a screenshot along with the HAR file:

```bash
python scripts/capture_har.py https://example.com \
    -o capture.har \
    --screenshot screenshot.png
```

### Debug Mode (Visible Browser)

See what the browser is doing:

```bash
python scripts/capture_har.py https://example.com --headed
```

This opens a visible browser window so you can watch the capture process.

### Set Timeout

Change the navigation timeout (default: 30 seconds):

```bash
# Wait up to 60 seconds for slow pages
python scripts/capture_har.py https://slow-site.com --timeout 60000
```

### Combine Options

```bash
python scripts/capture_har.py https://theaidigest.org/village?day=265 \
    --wait 10000 \
    --wait-for ".agent-list" \
    --javascript "expandAllAgents()" \
    --screenshot village_day_265.png \
    -o data/raw/village_day_265.har
```

---

## Real-World Examples

### Example 1: Capture AI Village Data

Recreate Simon Willison's original capture:

```bash
python scripts/capture_har.py https://theaidigest.org/village?day=265 \
    --wait 10000 \
    -o data/raw/theaidigest-org-village.har
```

### Example 2: Capture API-Heavy Application

For applications that make many API calls:

```bash
python scripts/capture_har.py https://dashboard.example.com \
    --wait 5000 \
    --wait-for ".dashboard-loaded" \
    -o data/raw/dashboard.har
```

### Example 3: Capture with Authentication (Cookie)

If you need to capture authenticated content, use the `--headed` option and log in manually:

```bash
# 1. Run in headed mode
python scripts/capture_har.py https://app.example.com --headed

# 2. Manually log in when browser opens
# 3. The capture continues after login
```

### Example 4: Trigger and Capture

For pages that need interaction to load data:

```bash
python scripts/capture_har.py https://example.com \
    --javascript "document.querySelector('#load-all').click()" \
    --wait 5000 \
    -o data/raw/loaded_data.har
```

---

## Complete Workflow

### From Capture to Report

```bash
# Step 0: Capture HAR from live site
python scripts/capture_har.py https://theaidigest.org/village?day=265 \
    --wait 10000 \
    -o data/raw/live_capture.har

# Step 1: Extract response bodies
python scripts/extract_har.py data/raw/live_capture.har \
    -o data/extracted/live \
    -m data/extracted/live_manifest.json

# Step 2: Search for events
python scripts/search_events.py data/extracted/live \
    -q "Rob Pike" \
    -o data/filtered/rob_pike.json

# Step 3: Generate report
python scripts/timeline_to_markdown.py data/filtered/rob_pike.json \
    -o output/rob_pike_investigation.md \
    -t "Rob Pike Email Investigation"
```

### Workflow Diagram

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Live URL   │────▶│capture_har  │────▶│ extract_har │────▶│   search    │
│             │     │    .py      │     │    .py      │     │   _events   │
└─────────────┘     └─────────────┘     └─────────────┘     └─────────────┘
       │                   │                   │                   │
       ▼                   ▼                   ▼                   ▼
   Website            HAR file           JSON files          Timeline
```

---

## Troubleshooting

### Error: "Playwright is not installed"

```
Error: Playwright is not installed.

To install Playwright:
  pip install playwright
  playwright install chromium
```

**Solution:** Follow the installation instructions in the error message.

### Error: "Navigation timeout"

```
Warning: Navigation timeout after 30000ms, continuing anyway...
```

This is usually OK - it means the page is slow but the capture continues. If you need more time:

```bash
python scripts/capture_har.py https://slow-site.com --timeout 60000
```

### Error: "Selector not found"

```
Warning: Selector '.content-loaded' not found within 30000ms
```

The element you're waiting for doesn't exist or takes too long to appear. Try:
1. Check the selector is correct
2. Increase timeout: `--timeout 60000`
3. Use `--headed` to see what's happening

### Empty or Small HAR File

If the HAR file has few entries:

1. **Add wait time:** The page might load data after initial render
   ```bash
   python scripts/capture_har.py https://example.com --wait 10000
   ```

2. **Check for JavaScript:** Use `--headed` to see if the page needs interaction

3. **Try scrolling:** Some sites lazy-load content
   ```bash
   python scripts/capture_har.py https://example.com \
       --javascript "window.scrollTo(0, document.body.scrollHeight)" \
       --wait 3000
   ```

### Linux: Browser Launch Fails

Install required system libraries:

```bash
# Ubuntu/Debian
sudo apt-get install libnss3 libatk1.0-0 libatk-bridge2.0-0 \
    libcups2 libdrm2 libxkbcommon0 libxcomposite1 libxdamage1 \
    libxfixes3 libxrandr2 libgbm1 libpango-1.0-0 libcairo2 libasound2
```

### Windows: Slow Browser Launch

First launch may be slow as Windows Defender scans the browser. Subsequent launches should be faster.

### macOS: Security Warning

If you see "Chromium can't be opened because it is from an unidentified developer":

1. Go to System Preferences > Security & Privacy
2. Click "Allow Anyway"
3. Try running the capture again

---

## How It Works

### What is Headless Chromium?

**Headless Chromium** is a full Chrome/Chromium browser running without a visible window. It:

- Executes JavaScript exactly like a regular browser
- Renders pages completely (including CSS, images, fonts)
- Makes real HTTP requests that can be captured
- Runs faster than headed mode (no GPU rendering for display)

```
┌─────────────────────────────────────────────────────────────────────┐
│                    HEADLESS vs HEADED BROWSER                        │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│   HEADED (--headed flag):                                           │
│   ┌─────────────────────────────────────────┐                       │
│   │  Visible browser window appears         │                       │
│   │  You can watch the page load            │                       │
│   │  Useful for debugging                   │                       │
│   │  Slower (GPU rendering for display)     │                       │
│   └─────────────────────────────────────────┘                       │
│                                                                      │
│   HEADLESS (default):                                               │
│   ┌─────────────────────────────────────────┐                       │
│   │  No visible window                      │                       │
│   │  Runs in background                     │                       │
│   │  Perfect for automation/CI              │                       │
│   │  Faster execution                       │                       │
│   └─────────────────────────────────────────┘                       │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

### Under the Hood

`capture_har.py` uses Playwright's built-in HAR recording feature:

```python
# Create browser context with HAR recording
context = await browser.new_context(
    record_har_path="output.har",
    record_har_content="embed"  # Include response bodies
)

# Navigate and interact
page = await context.new_page()
await page.goto(url)

# Close context - this flushes the HAR file
await context.close()
```

### Step-by-Step Execution Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│               HEADLESS CHROMIUM CAPTURE SEQUENCE                     │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│   1. LAUNCH BROWSER                                                 │
│      └── Playwright downloads/uses Chromium (~200MB)                │
│      └── Browser process starts (invisible)                         │
│      └── No window appears on screen                                │
│                                                                      │
│   2. CREATE RECORDING CONTEXT                                       │
│      └── record_har_path="output.har" - where to save               │
│      └── record_har_content="embed" - include response bodies       │
│      └── All network traffic now being logged                       │
│                                                                      │
│   3. NAVIGATE TO URL                                                │
│      └── page.goto(url, wait_until="networkidle")                  │
│      └── Browser loads page like a real user                        │
│      └── JavaScript executes, API calls made                        │
│                                                                      │
│   4. WAIT FOR CONTENT (optional)                                    │
│      └── --wait 10000: Sleep for 10 seconds                        │
│      └── --wait-for ".loaded": Wait for CSS selector               │
│      └── Allows async JavaScript to complete                        │
│                                                                      │
│   5. TAKE SCREENSHOT (optional)                                     │
│      └── page.screenshot(path="screenshot.png")                     │
│      └── Full-page or viewport capture                              │
│      └── Useful for visual verification                             │
│                                                                      │
│   6. CLOSE CONTEXT                                                  │
│      └── context.close() flushes HAR to disk                       │
│      └── All recorded traffic written to file                       │
│      └── Browser process terminates                                 │
│                                                                      │
│   RESULT: Complete HAR file with all HTTP requests/responses        │
└─────────────────────────────────────────────────────────────────────┘
```

### Screenshot Capture

Screenshots are taken using Playwright's screenshot API:

```python
# Capture viewport (what's visible)
await page.screenshot(path="screenshot.png")

# Capture full page (entire scrollable content)
await page.screenshot(path="full_page.png", full_page=True)
```

Screenshots are useful for:
- **Verification**: Confirm the page loaded correctly
- **Documentation**: Record what was captured
- **Debugging**: See what the headless browser saw

### HAR Structure Created

The captured HAR file follows the W3C HAR 1.2 specification:

```json
{
  "log": {
    "version": "1.2",
    "creator": { "name": "Playwright", "version": "1.40.0" },
    "entries": [
      {
        "request": {
          "method": "GET",
          "url": "https://example.com/api/data",
          "headers": [...]
        },
        "response": {
          "status": 200,
          "content": {
            "mimeType": "application/json",
            "text": "{ ... actual response data ... }"
          }
        }
      }
    ]
  }
}
```

### Why Playwright?

| Feature | Playwright | Selenium | Puppeteer |
|---------|------------|----------|-----------|
| HAR recording | Built-in | Requires extension | Manual |
| Async support | Native | Limited | Native |
| Browser install | Automatic | Manual | Automatic |
| Cross-platform | Yes | Yes | Yes |
| Python support | First-class | First-class | Node.js only |

Playwright provides the cleanest API for HAR capture with `record_har_path`.

---

## Command Reference

```
python scripts/capture_har.py <url> [options]

Positional Arguments:
  url                   URL to capture (https:// prefix added if missing)

Options:
  -o, --output PATH     Output HAR file (default: auto-named from URL)
  -w, --wait MS         Wait time in milliseconds after page load (default: 0)
  --wait-for SELECTOR   Wait for CSS selector to appear
  -j, --javascript CODE Execute JavaScript after page load
  -s, --screenshot PATH Save screenshot to this path
  --headed              Run with visible browser (for debugging)
  -t, --timeout MS      Navigation timeout in milliseconds (default: 30000)
  -h, --help            Show help message
```

---

## See Also

- [Findings Report](FINDINGS.md) - Live capture results and analysis
- [User Guide](USER_GUIDE.md) - Complete workflow instructions
- [Quick Start Guide](QUICK_START.md) - 14 educational use cases
- [Developer Guide](DEVELOPER_GUIDE.md) - Technical documentation
- [Troubleshooting](TROUBLESHOOTING.md) - General problem solving
- [shot-scraper](https://shot-scraper.datasette.io/) - Simon Willison's original tool
