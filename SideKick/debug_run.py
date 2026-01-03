import asyncio
from Evalutor import process_message
from langchain_core.messages import AIMessage, ToolMessage

async def run_debug():
    question = "Tell me the latest USD/INR Exchange Rate"
    criteria = "An accurate answer"
    history = []
    thread_id = "debug_thread_1"
    
    print(f"User: {question}")
    
    async for updated_history in process_message(question, criteria, history, thread_id):
        # We only print the latest additions to avoid spam, but for debug let's dump the last message
        last_msg = updated_history[-1]
        content = last_msg['content']
        role = last_msg['role']
        print(f"--- {role.upper()} ---")
        print(content)
        print("-------------------")

if __name__ == "__main__":
    asyncio.run(run_debug())
