# Troubleshooting Guide

Solutions to common problems you may encounter.

---

## Table of Contents

1. [Python Issues](#python-issues)
2. [File and Path Issues](#file-and-path-issues)
3. [Script Errors](#script-errors)
4. [Output Problems](#output-problems)
5. [HAR File Issues](#har-file-issues)
6. [Search Issues](#search-issues)
7. [Platform-Specific Issues](#platform-specific-issues)

---

## Python Issues

### Problem: "python: command not found" or "'python' is not recognized"

**Symptoms:**
```
'python' is not recognized as an internal or external command
```
or
```
bash: python: command not found
```

**Solutions:**

1. **Try `python3` instead:**
   ```bash
   python3 --version
   python3 scripts/extract_har.py --help
   ```

2. **Try `py` (Windows only):**
   ```bash
   py --version
   py scripts/extract_har.py --help
   ```

3. **Check if Python is installed:**
   - Windows: Search for "Python" in Start menu
   - Mac: Run `which python3`
   - Linux: Run `which python3`

4. **Install Python:**
   - Download from https://www.python.org/downloads/
   - **IMPORTANT:** Check "Add Python to PATH" during installation

5. **Restart your terminal** after installing

---

### Problem: Wrong Python version

**Symptoms:**
```
SyntaxError: invalid syntax
```
or errors about missing features

**Check your version:**
```bash
python --version
```

**Solution:** You need Python 3.8 or higher. If you have an older version:
1. Download the latest Python from https://www.python.org/downloads/
2. Install alongside your existing version
3. Use `python3` or `py -3` to run the newer version

---

### Problem: "ModuleNotFoundError: No module named 'X'"

**Symptoms:**
```
ModuleNotFoundError: No module named 'pathlib'
```

**Solution:** This project uses only standard library modules. If you see this error:
1. Make sure you're using Python 3.8+
2. Try running with `python3` instead of `python`
3. Reinstall Python if the error persists

---

### Problem: DeprecationWarning about datetime

**Symptoms:**
```
DeprecationWarning: datetime.datetime.utcnow() is deprecated
```

**Solution:** This is a warning, not an error. The scripts still work correctly. To fix it permanently, see the Developer Guide section on updating the datetime code.

---

## File and Path Issues

### Problem: "No such file or directory"

**Symptoms:**
```
FileNotFoundError: [Errno 2] No such file or directory: 'data/raw/theaidigest-org-village.har'
```

**Solutions:**

1. **Check your current directory:**
   ```bash
   # Windows
   cd

   # Mac/Linux
   pwd
   ```
   Make sure you're in the project folder.

2. **Navigate to the correct folder:**
   ```bash
   cd simonception
   ```

3. **Use full paths from project root:**
   ```bash
   python scripts/extract_har.py data/raw/theaidigest-org-village.har
   ```

4. **Check if the file exists:**
   ```bash
   # Windows
   dir data\raw

   # Mac/Linux
   ls data/raw
   ```

---

### Problem: Permission denied

**Symptoms:**
```
PermissionError: [Errno 13] Permission denied
```

**Solutions:**

1. **Check if the file is open** in another program (editor, Excel, etc.)

2. **Check folder permissions:**
   - Windows: Right-click folder → Properties → Security
   - Mac/Linux: Run `ls -la` to see permissions

3. **Run as administrator** (Windows) or with `sudo` (Mac/Linux) - use carefully!

4. **Choose a different output location:**
   ```bash
   python scripts/extract_har.py data/raw/file.har -o C:\Users\YourName\Desktop\output
   ```

---

### Problem: Path with spaces not working

**Symptoms:**
```
Error: File not found: C:\Users\My
```

**Solution:** Wrap paths with spaces in quotes:
```bash
python scripts/extract_har.py "C:\Users\My Documents\file.har" -o "C:\My Output"
```

---

## Script Errors

### Problem: "Invalid JSON" error

**Symptoms:**
```
json.JSONDecodeError: Expecting property name
```

**Solutions:**

1. **Check the HAR file is valid JSON:**
   ```bash
   python -m json.tool data/raw/theaidigest-org-village.har
   ```
   If this shows an error, the file is corrupted.

2. **Re-download or re-capture the HAR file**

3. **Check file encoding** - HAR files must be UTF-8

---

### Problem: Script runs but produces no output

**Symptoms:**
- Script completes without errors
- No files are created
- "0 files extracted" or "0 events found"

**Solutions:**

1. **For extract_har.py:**
   - Check that the HAR file contains entries: `python -m json.tool data/raw/file.har | head`
   - Try without MIME filter: remove the `-f` option

2. **For search_events.py:**
   - Try a broader search term
   - Check case sensitivity: add `-s` for exact case
   - Verify files exist in input directory

3. **Check the input directory is correct:**
   ```bash
   # List files in input directory
   dir data\extracted\responses
   ```

---

### Problem: UnicodeDecodeError

**Symptoms:**
```
UnicodeDecodeError: 'utf-8' codec can't decode byte
```

**Solutions:**

1. **The HAR file may not be UTF-8 encoded.** Try opening it in a text editor and saving as UTF-8.

2. **There may be binary content in responses.** These are skipped automatically, but if the whole file has issues, re-export the HAR file.

---

## Output Problems

### Problem: Markdown displays as raw text

**Symptoms:**
- You see `# Title` instead of formatted heading
- `**bold**` appears literally instead of **bold**

**Solutions:**

1. **Use a Markdown viewer:**
   - VS Code: Install Markdown Preview extension, press `Ctrl+Shift+V`
   - Online: Paste into https://markdownlivepreview.com/
   - GitHub: Upload the file to see formatted preview

2. **Convert to HTML:**
   ```bash
   # If you have pandoc installed
   pandoc output/report.md -o output/report.html
   ```

---

### Problem: Agent shows as "unknown"

**Symptoms:**
```
| Time | Agent | Type |
|------|-------|------|
| 18:37 | unknown | progress_update |
```

**Solution:** This was a bug that's been fixed. If you still see it:
1. Make sure you have the latest version of `search_events.py`
2. Re-run the search command

---

### Problem: Duplicate events in output

**Symptoms:**
- Same event appears multiple times
- Event count is higher than expected

**Solution:** This was a bug that's been fixed. If you still see duplicates:
1. Make sure you have the latest version of `search_events.py`
2. The fix involved properly stopping recursion when actions are found

---

### Problem: Timestamps show wrong timezone

**Symptoms:**
- Times don't match what you expected
- Events appear in wrong order

**Explanation:** All timestamps in this project are in UTC (Coordinated Universal Time). To convert to your local time:
- US Eastern: UTC - 5 hours (or -4 during daylight saving)
- US Pacific: UTC - 8 hours (or -7 during daylight saving)
- UK: UTC + 0 (or +1 during British Summer Time)
- Central Europe: UTC + 1 (or +2 during summer)

---

## HAR File Issues

### Problem: HAR file is too large

**Symptoms:**
- Script is very slow
- Memory errors
- Computer becomes unresponsive

**Solutions:**

1. **Filter by MIME type:**
   ```bash
   python scripts/extract_har.py file.har -f json
   ```
   This skips images, CSS, JavaScript, etc.

2. **Process the HAR file in chunks** (advanced - requires modifying the script)

3. **Capture a smaller HAR file** by stopping recording sooner

---

### Problem: HAR file from different tool doesn't work

**Symptoms:**
- Extraction works but no useful data
- Different structure than expected

**Solution:** Different tools produce slightly different HAR structures. Check:
1. Is the response content in `response.content.text`?
2. Is the MIME type in `response.content.mimeType`?

You may need to modify `extract_har.py` to handle the different structure.

---

### Problem: Base64-encoded content not decoded

**Symptoms:**
- Output contains gibberish like `eyJhZ2VudCI6...`
- Files are larger than expected

**Solution:** The script should automatically decode base64 content. If it's not working:
1. Check that `response.content.encoding` is set to `"base64"`
2. The content may be double-encoded - rare but possible

---

## Search Issues

### Problem: Search finds nothing when it should

**Symptoms:**
- "Found 0 matching events"
- You know the data contains your search term

**Solutions:**

1. **Check case sensitivity:**
   ```bash
   # Try case-insensitive (default)
   python scripts/search_events.py data/extracted/responses -q "rob pike"

   # This is different from:
   python scripts/search_events.py data/extracted/responses -q "Rob Pike"
   ```

2. **Try partial matches:**
   ```bash
   # Instead of full name:
   python scripts/search_events.py data/extracted/responses -q "Pike"
   ```

3. **Check special characters:**
   - Wrap queries with special characters in quotes
   - Some characters may need escaping

4. **Verify the extracted files contain the data:**
   ```bash
   # Windows
   findstr /s "Pike" data\extracted\responses\*

   # Mac/Linux
   grep -r "Pike" data/extracted/responses/
   ```

---

### Problem: Search finds too many results

**Symptoms:**
- Hundreds of events returned
- Results include irrelevant matches

**Solutions:**

1. **Use more specific queries:**
   ```bash
   # Instead of:
   python scripts/search_events.py ... -q "email"

   # Try:
   python scripts/search_events.py ... -q "Rob Pike"
   ```

2. **Search for specific event types:**
   ```bash
   python scripts/search_events.py ... -q "completion"
   ```

3. **Filter results manually** by reviewing the JSON output

---

## Platform-Specific Issues

### Windows

**Problem: Backslashes vs forward slashes**
- Windows uses `\` for paths, Unix uses `/`
- Python accepts both, but some commands are picky

**Solution:** Use forward slashes in Python scripts, or escape backslashes:
```bash
# These all work:
python scripts/extract_har.py data/raw/file.har
python scripts/extract_har.py data\raw\file.har
python scripts/extract_har.py "data\\raw\\file.har"
```

**Problem: Line endings**
- Windows uses `\r\n`, Unix uses `\n`
- May cause issues with files created on different systems

**Solution:** Use a text editor that can handle both (VS Code, Notepad++)

---

### Mac

**Problem: `python` vs `python3`**
- Mac often has both Python 2 and Python 3 installed
- `python` might point to Python 2

**Solution:** Always use `python3`:
```bash
python3 scripts/extract_har.py --help
```

**Problem: Security warnings about unsigned apps**
- "Cannot open because the developer cannot be verified"

**Solution:** This project doesn't install any apps, just Python scripts. If you see this for Python itself, go to System Preferences → Security & Privacy and allow it.

---

### Linux

**Problem: Permission denied for scripts**
- Scripts not executable

**Solution:** Add execute permission:
```bash
chmod +x scripts/*.py
./scripts/extract_har.py --help
```

**Problem: Missing Python packages**
- "python3-dev" or similar required

**Solution:** Install development packages:
```bash
# Ubuntu/Debian
sudo apt install python3 python3-dev

# CentOS/RHEL
sudo yum install python3 python3-devel
```

---

## Still Stuck?

If none of these solutions work:

1. **Check the exact error message** - copy it exactly
2. **Note your operating system** - Windows 10, Mac Ventura, Ubuntu 22.04, etc.
3. **Note your Python version** - run `python --version`
4. **Check if others have the same issue** - search the error message online
5. **Ask for help** - include all the above information

---

## See Also

- [User Guide](USER_GUIDE.md) - Step-by-step instructions
- [Developer Guide](DEVELOPER_GUIDE.md) - Technical documentation
- [Glossary](GLOSSARY.md) - Term definitions
