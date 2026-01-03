from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START
from langgraph.graph.message import add_messages
from dotenv import load_dotenv
import gradio as gr
from langgraph.prebuilt import ToolNode, tools_condition
import requests
import os
from langchain_core.tools import Tool
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langchain_community.agent_toolkits import PlayWrightBrowserToolkit
from playwright.async_api import async_playwright
import asyncio

# Load environment variables
load_dotenv(override=True)

# Define state
class State(TypedDict):
    messages: Annotated[list, add_messages]

# Define Push Tool
pushover_token = os.getenv("PUSHOVER_TOKEN")
pushover_user = os.getenv("PUSHOVER_USER")
pushover_url = "https://api.pushover.net/1/messages.json"

def push(text: str):
    """Send a push notification to the user"""
    if pushover_token and pushover_user:
        requests.post(pushover_url, data = {"token": pushover_token, "user": pushover_user, "message": text})
    else:
        print(f"Push notification skipped (missing creds): {text}")

tool_push = Tool(
    name="send_push_notification",
    func=push,
    description="useful for when you want to send a push notification"
)

async def main():
    # Setup Async Playwright
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        toolkit = PlayWrightBrowserToolkit.from_browser(async_browser=browser)
        tools = toolkit.get_tools()
        
        all_tools = tools + [tool_push]

        # Setup LLM and Graph
        llm = ChatOpenAI(model="gpt-4o-mini")
        llm_with_tools = llm.bind_tools(all_tools)

        def chatbot(state: State):
            return {"messages": [llm_with_tools.invoke(state["messages"])]}

        graph_builder = StateGraph(State)
        graph_builder.add_node("chatbot", chatbot)
        graph_builder.add_node("tools", ToolNode(tools=all_tools))
        graph_builder.add_conditional_edges("chatbot", tools_condition, "tools")
        graph_builder.add_edge("tools", "chatbot")
        graph_builder.add_edge(START, "chatbot")

        memory = MemorySaver()
        graph = graph_builder.compile(checkpointer=memory)

        # Gradio Chat Interface
        config = {"configurable": {"thread_id": "1"}}

        async def chat(user_input: str, history):
            result = await graph.ainvoke({"messages": [{"role": "user", "content": user_input}]}, config=config)
            return result["messages"][-1].content

        # Launch Gradio
        # Note: In a script, launch() blocks. We might need to keep the playwright context alive.
        # But if we await launch(), it will block this async function.
        # Since we are inside 'async with async_playwright', the browser remains open while we wait.
        
        demo = gr.ChatInterface(chat, type="messages")
        
        # When running in a script with async loop, basic launch() might try to use asyncio.
        # To avoid conflicts, we rely on Gradio's standard behavior.
        # However, we need to ensure the browser doesn't close.
        # 'prevent_thread_lock=True' allows us to manually wait, but standard blocking is fine here as long as it handles the loop.
        
        print("Starting Gradio...")
        # We start the server. Since we are in an async function, we can't block the loop with a sync call easily unless Gradio handles it.
        # Gradio's launch() is synchronous by default but can be run in async apps?
        # Actually, for async apps, usually one uses `demo.queue().launch()`?
        
        demo.launch(server_name="0.0.0.0", share=False, inbrowser=True) 

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
