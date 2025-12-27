#!/usr/bin/env python3
"""
capture_har.py - Capture HAR files using Playwright

Recreates the core functionality of Simon Willison's shot-scraper har command.
This script launches a headless browser, navigates to a URL, and records all
network traffic in HAR (HTTP Archive) format.

Usage:
    python capture_har.py https://example.com --wait 5000 -o capture.har

Requires:
    pip install playwright
    playwright install chromium

Examples:
    # Basic capture
    python scripts/capture_har.py https://example.com -o example.har

    # Wait 10 seconds for JavaScript to execute
    python scripts/capture_har.py https://theaidigest.org/village?day=265 --wait 10000

    # Wait for specific element to appear
    python scripts/capture_har.py https://example.com --wait-for ".loaded"

    # Execute JavaScript after page load
    python scripts/capture_har.py https://example.com --javascript "window.scrollTo(0, 1000)"

    # Capture with screenshot
    python scripts/capture_har.py https://example.com -o site.har --screenshot site.png

    # Debug mode (visible browser)
    python scripts/capture_har.py https://example.com --headed
"""

import argparse
import asyncio
import re
import sys
from pathlib import Path
from urllib.parse import urlparse


def check_playwright_installed() -> bool:
    """Check if playwright is installed."""
    try:
        import playwright
        return True
    except ImportError:
        return False


def slugify(url: str, max_length: int = 50) -> str:
    """Convert URL to a safe filename slug."""
    parsed = urlparse(url)
    text = parsed.netloc + parsed.path
    text = re.sub(r'[^a-zA-Z0-9]+', '_', text)
    text = text.strip('_')
    return text[:max_length] if text else 'capture'


def generate_output_filename(url: str) -> str:
    """Generate a default output filename from URL."""
    slug = slugify(url)
    return f"{slug}.har"


async def capture_har(
    url: str,
    output: str,
    wait_ms: int = 0,
    wait_for: str = None,
    javascript: str = None,
    screenshot: str = None,
    headless: bool = True,
    timeout: int = 30000
) -> dict:
    """
    Capture a HAR file from a URL using Playwright.

    Args:
        url: The URL to capture
        output: Path for the output HAR file
        wait_ms: Milliseconds to wait after page load
        wait_for: CSS selector to wait for
        javascript: JavaScript code to execute after load
        screenshot: Path to save a screenshot
        headless: Run browser in headless mode
        timeout: Navigation timeout in milliseconds

    Returns:
        dict with capture statistics
    """
    from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeout

    stats = {
        'url': url,
        'output': output,
        'success': False,
        'error': None,
        'screenshot': None
    }

    try:
        async with async_playwright() as p:
            # Launch browser
            browser = await p.chromium.launch(headless=headless)

            # Create context with HAR recording enabled
            context = await browser.new_context(
                record_har_path=output,
                record_har_content="embed"  # Embed response content in HAR
            )

            page = await context.new_page()

            # Navigate to URL
            print(f"Navigating to: {url}")
            try:
                await page.goto(url, wait_until="networkidle", timeout=timeout)
            except PlaywrightTimeout:
                print(f"Warning: Navigation timeout after {timeout}ms, continuing anyway...")

            # Wait for specified time
            if wait_ms > 0:
                print(f"Waiting {wait_ms}ms for JavaScript...")
                await page.wait_for_timeout(wait_ms)

            # Wait for specific selector
            if wait_for:
                print(f"Waiting for selector: {wait_for}")
                try:
                    await page.wait_for_selector(wait_for, timeout=timeout)
                except PlaywrightTimeout:
                    print(f"Warning: Selector '{wait_for}' not found within {timeout}ms")

            # Execute JavaScript if provided
            if javascript:
                print(f"Executing JavaScript...")
                result = await page.evaluate(javascript)
                if result is not None:
                    print(f"JavaScript result: {result}")

            # Take screenshot if requested
            if screenshot:
                print(f"Taking screenshot: {screenshot}")
                await page.screenshot(path=screenshot, full_page=True)
                stats['screenshot'] = screenshot

            # Close context to flush HAR file
            await context.close()
            await browser.close()

            stats['success'] = True
            print(f"HAR file saved to: {output}")

    except Exception as e:
        stats['error'] = str(e)
        print(f"Error: {e}", file=sys.stderr)

    return stats


def main():
    parser = argparse.ArgumentParser(
        description="Capture HAR files using Playwright (recreates shot-scraper har)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s https://example.com -o example.har
  %(prog)s https://theaidigest.org/village?day=265 --wait 10000
  %(prog)s https://example.com --wait-for ".content-loaded"
  %(prog)s https://example.com --javascript "window.scrollTo(0, 1000)"
  %(prog)s https://example.com --headed --screenshot page.png

Requirements:
  pip install playwright
  playwright install chromium
        """
    )

    parser.add_argument(
        'url',
        help="URL to capture"
    )

    parser.add_argument(
        '-o', '--output',
        help="Output HAR file path (default: auto-generated from URL)"
    )

    parser.add_argument(
        '-w', '--wait',
        type=int,
        default=0,
        metavar='MS',
        help="Wait time in milliseconds after page load (default: 0)"
    )

    parser.add_argument(
        '--wait-for',
        metavar='SELECTOR',
        help="Wait for CSS selector to appear before capturing"
    )

    parser.add_argument(
        '-j', '--javascript',
        metavar='CODE',
        help="Execute JavaScript code after page load"
    )

    parser.add_argument(
        '-s', '--screenshot',
        metavar='PATH',
        help="Also save a screenshot to this path"
    )

    parser.add_argument(
        '--headed',
        action='store_true',
        help="Run with visible browser window (for debugging)"
    )

    parser.add_argument(
        '-t', '--timeout',
        type=int,
        default=30000,
        metavar='MS',
        help="Navigation timeout in milliseconds (default: 30000)"
    )

    args = parser.parse_args()

    # Check if playwright is installed
    if not check_playwright_installed():
        print("Error: Playwright is not installed.", file=sys.stderr)
        print("\nTo install Playwright:", file=sys.stderr)
        print("  pip install playwright", file=sys.stderr)
        print("  playwright install chromium", file=sys.stderr)
        sys.exit(1)

    # Validate URL
    parsed = urlparse(args.url)
    if not parsed.scheme:
        args.url = 'https://' + args.url
    elif parsed.scheme not in ('http', 'https'):
        print(f"Error: Invalid URL scheme: {parsed.scheme}", file=sys.stderr)
        sys.exit(1)

    # Generate output filename if not provided
    output = args.output or generate_output_filename(args.url)

    # Ensure output directory exists
    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Run the async capture
    stats = asyncio.run(capture_har(
        url=args.url,
        output=output,
        wait_ms=args.wait,
        wait_for=args.wait_for,
        javascript=args.javascript,
        screenshot=args.screenshot,
        headless=not args.headed,
        timeout=args.timeout
    ))

    # Exit with appropriate code
    sys.exit(0 if stats['success'] else 1)


if __name__ == '__main__':
    main()
