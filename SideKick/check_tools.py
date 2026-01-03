from langchain_community.agent_toolkits import PlayWrightBrowserToolkit
from langchain_community.tools.playwright.utils import create_async_playwright_browser
import asyncio

async def main():
    browser = create_async_playwright_browser(headless=True)
    toolkit = PlayWrightBrowserToolkit.from_browser(async_browser=browser)
    tools = toolkit.get_tools()
    print("Available tools:")
    for t in tools:
        print(f"- {t.name}: {t.description}")

if __name__ == "__main__":
    asyncio.run(main())
