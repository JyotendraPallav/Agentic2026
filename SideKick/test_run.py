import asyncio
from Evalutor import process_message

async def run_test():
    question = "Tell me the latest USD/INR Exchange Rate"
    criteria = "An accurate answer"
    history = []
    thread_id = "test_thread_1"
    
    print(f"User: {question}")
    
    async for updated_history in process_message(question, criteria, history, thread_id):
        # We only print the latest additions to avoid spam, but for debug let's dump the last message
        last_msg = updated_history[-1]
        print(f"{last_msg['role'].upper()}: {last_msg['content']}")



if __name__ == "__main__":
    asyncio.run(run_test())
