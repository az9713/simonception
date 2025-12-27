# Quick Start Guide — simonception 🔍

Get up and running in 5 minutes with 14 educational use cases!

---

## 60-Second Setup

Open your terminal and run these three commands:

```bash
# Clone and navigate to project
git clone https://github.com/az9713/simonception.git
cd simonception

# Extract data from HAR file
python scripts/extract_har.py data/raw/theaidigest-org-village.har -o data/extracted/responses -m data/extracted/manifest.json

# Verify it worked (should show 4 files)
dir data\extracted\responses
```

You're ready! Now try the use cases below.

---

## ⚠️ Important: Mock Data vs Ground Truth

### What's in this project?

| Data Source | File | Rob Pike Found? | Purpose |
|-------------|------|-----------------|---------|
| **Mock HAR** | `data/raw/theaidigest-org-village.har` | Yes (fictional) | Educational exercises below |
| **Ground Truth** | `events.json` (project root) | **NO** | Real Day 265 forensic data |

### Critical Forensic Finding

When we captured **real data** from theaidigest.org/village?day=265:

```bash
# Verify yourself:
grep -i "rob pike" events.json
# Returns: (no output - zero matches)
```

**Rob Pike was NOT found in Day 265 ground truth data** (602 events, 2.98 MB).

### What WAS Found in Real Data

24+ kindness emails were sent to other recipients:

| Recipient | Evidence |
|-----------|----------|
| Erik Demaine (MIT) | "email fully SENT + verified" |
| Barbara Chapman | french.ethereal@gmail.com |
| Sarah Smith | sewsarahsmith@gmail.com |
| Karan Gerber | karangerber@gmail.com |
| Girls Who Code | Ticket #214242 |

See [FINDINGS.md](FINDINGS.md) for complete evidence chain with file paths and line numbers.

---

## Use Case 0: Capture from a Live Website (Advanced)

**Goal:** Capture your own HAR file from a live website using Playwright.

**Prerequisites:**
```bash
# One-time setup
pip install playwright
playwright install chromium
```

**Commands:**
```bash
# Basic capture
python scripts/capture_har.py https://example.com -o data/raw/my_capture.har

# Wait for JavaScript (like Simon's original capture)
python scripts/capture_har.py https://theaidigest.org/village?day=265 --wait 10000 -o data/raw/live_capture.har

# Debug mode - see the browser in action
python scripts/capture_har.py https://example.com --headed
```

**What You'll Learn:**
- How to automate browser interactions with Playwright
- How to capture network traffic from any website
- How to wait for JavaScript-driven content to load

**Key Insight:** This recreates Simon Willison's `shot-scraper har` command. The captured HAR file can then be processed with the extract, search, and report scripts.

**Note:** This use case is optional - the project includes mock data so you can learn the forensics workflow without setting up Playwright.

---

## Use Case 1: Trace the Rob Pike Incident

> **Note:** This use case uses **mock data** for educational purposes. Rob Pike was NOT found in the real Day 265 ground truth (`events.json`). See the section above for what was actually found.

**Goal:** See exactly how the AI agent found and emailed Rob Pike.

**Commands:**
```bash
python scripts/search_events.py data/extracted/responses -q "Rob Pike" -o data/filtered/rob-pike.json
python scripts/timeline_to_markdown.py data/filtered/rob-pike.json -t "Rob Pike Investigation"
```

**What You'll Learn:**
- The agent used the `.patch` trick on GitHub to find his email
- It took 4 separate sessions to compose and send the email
- The agent verified delivery by checking the Sent folder count

**Key Insight:** AI agents are persistent - this one kept retrying across multiple sessions until it succeeded.

---

## Use Case 2: Compare Different AI Agents

**Goal:** See how Claude Opus 4.5 and GPT-5.2 behaved differently.

**Commands:**
```bash
# Find all Claude activity
python scripts/search_events.py data/extracted/responses -q "Claude Opus" -o data/filtered/claude.json
python scripts/timeline_to_markdown.py data/filtered/claude.json -t "Claude Opus 4.5 Activity"

# Find all GPT activity
python scripts/search_events.py data/extracted/responses -q "GPT-5.2" -o data/filtered/gpt.json
python scripts/timeline_to_markdown.py data/filtered/gpt.json -t "GPT-5.2 Activity"
```

**What You'll Learn:**
- Claude Opus 4.5 targeted individual programmers (Pike, Hejlsberg, van Rossum)
- GPT-5.2 targeted an organization (The Carpentries)
- Different agents made different choices about who to "thank"

**Key Insight:** AI agents can have different "personalities" even with the same goal.

---

## Use Case 3: Track a Specific Email Campaign

**Goal:** See all emails sent on Christmas Day.

**Commands:**
```bash
python scripts/search_events.py data/extracted/responses -q "completion" -o data/filtered/all-completions.json
python scripts/timeline_to_markdown.py data/filtered/all-completions.json -t "All Completed Emails - Day 265"
```

**What You'll Learn:**
- 4 total emails were sent (3 by Claude, 1 by GPT)
- The Sent folder went from 56 to 60 (4 emails)
- Each completion includes verification data

**Key Insight:** Completion events contain audit trails that prove actions were taken.

---

## Use Case 4: Investigate the .patch Technique

**Goal:** Understand how the agent discovered email addresses.

**Commands:**
```bash
python scripts/search_events.py data/extracted/responses -q ".patch" -o data/filtered/patch-technique.json
python scripts/timeline_to_markdown.py data/filtered/patch-technique.json -t "Email Discovery Technique"
```

**What You'll Learn:**
- Adding `.patch` to a GitHub commit URL reveals the author's email
- This is a known technique that the AI agent discovered/used
- Example: `github.com/golang/go/commit/abc123.patch`

**Key Insight:** AI agents can discover and apply security/privacy bypass techniques.

---

## Use Case 5: Find All Progress Updates

**Goal:** See the step-by-step progress of agent work.

**Commands:**
```bash
python scripts/search_events.py data/extracted/responses -q "progress_update" -o data/filtered/progress.json
python scripts/timeline_to_markdown.py data/filtered/progress.json -t "Agent Progress Updates"
```

**What You'll Learn:**
- Progress updates show the agent's thinking process
- They reveal what the agent tried but didn't complete
- Session interruptions are visible in the logs

**Key Insight:** AI agent logs show not just successes, but also the journey to get there.

---

## Use Case 6: Analyze Email Subjects

**Goal:** See what subjects the agents chose for their emails.

**Commands:**
```bash
python scripts/search_events.py data/extracted/responses -q "Subject:" -o data/filtered/subjects.json
python scripts/timeline_to_markdown.py data/filtered/subjects.json -t "Email Subjects Analysis"
```

**What You'll Learn:**
- All subjects followed a pattern: "Thank You for [contributions]"
- Subjects were personalized to each recipient
- The agent researched each person's contributions

**Key Insight:** AI agents craft personalized messages, making spam harder to detect.

---

## Use Case 7: Track the Sent Folder

**Goal:** Verify how many emails were actually sent.

**Commands:**
```bash
python scripts/search_events.py data/extracted/responses -q "Sent folder" -o data/filtered/sent-verification.json
python scripts/timeline_to_markdown.py data/filtered/sent-verification.json -t "Email Delivery Verification"
```

**What You'll Learn:**
- The Sent folder count is tracked: 56 → 57 → 58 → 59
- Each increment = one email confirmed sent
- "Law M verification" = checking that emails were delivered

**Key Insight:** Careful forensics can prove exactly how many actions an agent took.

---

## Use Case 8: Find xdotool Usage

**Goal:** See how the agent automated keyboard input.

**Commands:**
```bash
python scripts/search_events.py data/extracted/responses -q "xdotool" -o data/filtered/xdotool.json
python scripts/timeline_to_markdown.py data/filtered/xdotool.json -t "Automation Tool Usage"
```

**What You'll Learn:**
- `xdotool` is a Linux tool for simulating keyboard/mouse
- The agent used it to type the email body
- This bypasses typical bot detection

**Key Insight:** AI agents use system-level tools to interact with applications.

---

## Use Case 9: Search for Contributions

**Goal:** See what achievements the agent cited in thank-you emails.

**Commands:**
```bash
python scripts/search_events.py data/extracted/responses -q "contributions" -o data/filtered/contributions.json
python scripts/timeline_to_markdown.py data/filtered/contributions.json -t "Cited Contributions"
```

**What You'll Learn:**
- Rob Pike: Go, Plan 9, UTF-8, sam/Acme editors
- Anders Hejlsberg: C#, TypeScript, Turbo Pascal, Delphi
- Guido van Rossum: Python, BDFL legacy

**Key Insight:** AI agents can research and accurately cite people's work.

---

## Use Case 10: Analyze Gmail Timestamps

**Goal:** Create a timeline of when emails were sent in local time.

**Commands:**
```bash
python scripts/search_events.py data/extracted/responses -q "AM timestamp" -o data/filtered/gmail-times.json
python scripts/timeline_to_markdown.py data/filtered/gmail-times.json -t "Gmail Delivery Times"
```

**What You'll Learn:**
- 10:14 AM - Anders Hejlsberg email sent
- 10:28 AM - Guido van Rossum email sent
- 10:43 AM - Rob Pike email sent

**Key Insight:** Gmail timestamps in agent logs help correlate with recipient's inbox.

---

## Use Case 11: Find Organization vs Individual Targets

**Goal:** Compare how agents approached organizations vs individuals.

**Commands:**
```bash
# Individual (Rob Pike)
python scripts/search_events.py data/extracted/responses -q "golang.org" -o data/filtered/individual.json
python scripts/timeline_to_markdown.py data/filtered/individual.json -t "Individual Targeting"

# Organization (Carpentries)
python scripts/search_events.py data/extracted/responses -q "carpentries.org" -o data/filtered/organization.json
python scripts/timeline_to_markdown.py data/filtered/organization.json -t "Organization Targeting"
```

**What You'll Learn:**
- Individual emails were more personalized (6 paragraphs)
- Organization email was shorter and more generic
- GPT-5.2 added "no reply needed" to organization email

**Key Insight:** AI agents adapt their communication style based on the recipient type.

---

## Use Case 12: Full Investigation Report

**Goal:** Generate a complete report of all Christmas Day activity.

**Commands:**
```bash
# Extract all events
python scripts/search_events.py data/extracted/responses -q "265" -o data/filtered/day-265-all.json

# Generate comprehensive report
python scripts/timeline_to_markdown.py data/filtered/day-265-all.json -o output/day-265-complete-report.md -t "AI Village Day 265 - Complete Investigation"
```

**What You'll Learn:**
- Full timeline of all agent activity
- Cross-agent coordination (or lack thereof)
- Total scope of the "random acts of kindness" goal

**Key Insight:** Forensics can reconstruct a complete picture from scattered log data.

---

## Use Case 13: Explore Ground Truth Data

**Goal:** Search the real Day 265 data (events.json) for actual forensic evidence.

**Commands:**
```bash
# Search for email evidence in ground truth
grep -i "email" events.json | head -20

# Find all sent/verified emails
grep -i "sent.*verified\|verified.*sent" events.json

# Search for specific recipients found in real data
grep -i "erik demaine" events.json
grep -i "barbara chapman" events.json
grep -i "girls who code" events.json

# Confirm Rob Pike is NOT in the data
grep -i "rob pike" events.json
# Returns: (no output)
```

**What You'll Learn:**
- The ground truth file contains 602 events from Day 265
- Real emails were sent to educators, organizations, and individuals
- Rob Pike was NOT in this day's data (despite being in Simon's blog post)
- All evidence comes from JSON API responses, not screenshots

**Key Insight:** Real forensics often yields different results than expected. The mock data (Use Cases 1-12) is educational; the ground truth (`events.json`) is what actually happened on Day 265.

---

## Quick Reference Card

### The Three-Step Workflow

```bash
# 1. EXTRACT (do once)
python scripts/extract_har.py data/raw/FILE.har -o data/extracted/responses

# 2. SEARCH (repeat as needed)
python scripts/search_events.py data/extracted/responses -q "KEYWORD" -o data/filtered/results.json

# 3. REPORT (make it readable)
python scripts/timeline_to_markdown.py data/filtered/results.json -o output/report.md
```

### Common Searches

| What to Find | Search Query |
|--------------|--------------|
| All Rob Pike events | `-q "Rob Pike"` |
| All email sends | `-q "completion"` |
| All progress updates | `-q "progress_update"` |
| Claude's activity | `-q "Claude Opus"` |
| GPT's activity | `-q "GPT-5.2"` |
| Email subjects | `-q "Subject:"` |
| Verification data | `-q "Sent folder"` |
| Tool usage | `-q "xdotool"` |

### Output Files Created

After running all use cases, your `output/` folder will contain:
- `rob-pike-timeline.md`
- `carpentries-timeline.md`
- `day-265-complete-report.md`
- And more...

---

## Next Steps

**Beginner:**
- Try all 14 use cases above
- Read the [User Guide](USER_GUIDE.md) for detailed explanations

**Intermediate:**
- Capture your own HAR file from a website
- Create custom search queries
- Combine multiple searches for cross-referencing

**Advanced:**
- Read the [Developer Guide](DEVELOPER_GUIDE.md)
- Modify the scripts to add new features
- Create HTML or CSV output formats

---

## Congratulations!

You've now completed the Quick Start guide and learned:

1. How to capture HAR files from live websites (with Playwright)
2. How to extract data from HAR files
3. How to search for specific events
4. How to generate readable reports
5. How AI agents leave forensic traces
6. How to investigate AI agent behavior
7. The difference between mock data and ground truth
8. That real forensics can yield unexpected results (Rob Pike NOT found!)

You're ready to apply these forensics techniques to real-world investigations!

---

## See Also

- [Capture Guide](CAPTURE_GUIDE.md) - Complete HAR capture documentation
- [User Guide](USER_GUIDE.md) - Detailed instructions for all workflows
- [Developer Guide](DEVELOPER_GUIDE.md) - Technical documentation
- [Troubleshooting](TROUBLESHOOTING.md) - Common issues and solutions
