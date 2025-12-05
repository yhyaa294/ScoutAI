import random
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
]

async def fetch_html(url: str) -> str:
    """
    Fetches the HTML content of a URL using Playwright in headless mode.
    Extracts the inner text of the body tag, removing scripts and styles.
    """
    async with async_playwright() as p:
        browser = None
        try:
            browser = await p.chromium.launch(headless=True)
            
            user_agent = random.choice(USER_AGENTS)
            context = await browser.new_context(
                user_agent=user_agent,
                viewport={'width': 1920, 'height': 1080}
            )
            
            page = await context.new_page()
            
            # Navigate and wait for DOM to load
            # 30 seconds timeout
            await page.goto(url, wait_until="domcontentloaded", timeout=30000)
            
            # Remove scripts and styles to ensure clean text extraction
            await page.evaluate("""
                () => {
                    const elements = document.querySelectorAll('script, style');
                    elements.forEach(el => el.remove());
                }
            """)
            
            # Extract inner_text of the body
            content = await page.locator("body").inner_text()
            
            return content.strip()
            
        except PlaywrightTimeoutError:
            return f"Error: Timeout while fetching {url}"
        except Exception as e:
            return f"Error: An error occurred while fetching {url}: {str(e)}"
        finally:
            if browser:
                await browser.close()
