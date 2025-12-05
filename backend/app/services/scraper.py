# /backend/app/services/scraper.py
import re
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError

class ScraperError(Exception):
    """Custom exception for scraping failures."""
    pass

async def fetch_page_content(url: str) -> str:
    """
    Fetches the text content of a webpage using Playwright.
    
    Args:
        url (str): The URL to scrape.
        
    Returns:
        str: Cleaned innerText of the page body.
        
    Raises:
        ScraperError: If the page fails to load or times out.
    """
    try:
        async with async_playwright() as p:
            # Launch the browser in headless mode
            browser = await p.chromium.launch(headless=True)
            
            # Create a new context with a standard user agent to avoid basic bot detection
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
            )
            
            page = await context.new_page()
            
            # Navigate to the URL with a 30-second timeout
            await page.goto(url, timeout=30000, wait_until="domcontentloaded")
            
            # Extract the innerText of the body
            # Using innerText is often better than textContent for visible text
            raw_text = await page.evaluate("document.body.innerText")
            
            await browser.close()
            
            # Clean the text: remove excessive newlines and whitespace
            # Replace multiple newlines with a single newline
            clean_text = re.sub(r'\n+', '\n', raw_text)
            # Strip leading/trailing whitespace
            clean_text = clean_text.strip()
            
            return clean_text

    except PlaywrightTimeoutError:
        raise ScraperError(f"Timeout while trying to load {url}")
    except Exception as e:
        raise ScraperError(f"Failed to scrape {url}: {str(e)}")
