import asyncio
import nest_asyncio
from Evalutor import process_message

nest_asyncio.apply()

async def run_verification():
    print("--- Starting Verification Run ---")
    question = "Tell me the latest USD/INR Exchange Rate"
    criteria = "Accuracy"
    history = []
    thread_id = "verify_thread_1"
    
    print(f"User: {question}")
    
    step_count = 0
    final_state_reached = False
    
    # process_message yields history updates. We need to watch the stream.
    async for updated_history in process_message(question, criteria, history, thread_id):
        step_count += 1
        last_msg = updated_history[-1]
        role = last_msg['role'].upper()
        content = last_msg['content']
        
        print(f"\n[{step_count}] {role}: {content[:200]}..." if len(content) > 200 else f"\n[{step_count}] {role}: {content}")
        
        if "Evaluator Feedback" in content:
            print("\n!!! EVALUATOR HAS SPOKEN !!!")
            final_state_reached = True
            
        # Safety break
        if step_count > 20:
            print("\n[STOP] Too many steps. Potential loop.")
            break
            
    if not final_state_reached:
        print("\n[WARNING] Finished stream without explicit Evaluator feedback visible in chat (or tool loop ended).")
    else:
        print("\n[SUCCESS] Evaluator ran.")

if __name__ == "__main__":
    asyncio.run(run_verification())
