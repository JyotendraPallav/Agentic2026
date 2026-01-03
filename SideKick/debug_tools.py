import asyncio
import nest_asyncio
from langchain_community.agent_toolkits import PlayWrightBrowserToolkit
from langchain_community.tools.playwright.utils import create_async_playwright_browser

nest_asyncio.apply()

async def debug_tools():
    print("Initializing Browser...")
    browser = create_async_playwright_browser(headless=False)
    toolkit = PlayWrightBrowserToolkit.from_browser(async_browser=browser)
    tools = {t.name: t for t in toolkit.get_tools()}
    
    print("Navigating to Google...")
    navigate = tools["navigate_browser"]
    await navigate.ainvoke({"url": "https://www.google.com/search?q=latest+USD+INR+rate"})
    
    print("Extracting Text...")
    extract = tools["extract_text"]
    content = await extract.ainvoke({})
    
    print(f"\n--- EXTRACTED CONTENT (Length: {len(content)}) ---")
    print(content[:500] + "...")
    
    if len(content) < 100:
        print("\n[WARNING] Content seems suspiciously short!")

if __name__ == "__main__":
    asyncio.run(debug_tools())
