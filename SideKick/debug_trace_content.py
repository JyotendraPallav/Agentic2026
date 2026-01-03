import asyncio
import nest_asyncio
from Evalutor import get_graph
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage, SystemMessage

nest_asyncio.apply()

async def debug_raw_trace():
    print("--- Starting RAW TRACE (Seeing what the Agent Sees) ---")
    graph = await get_graph()
    
    question = "Tell me the latest USD/INR Exchange Rate"
    criteria = "Accuracy"
    
    state = {
        "messages": [HumanMessage(content=question)],
        "success_criteria": criteria,
        "feedback_on_work": None,
        "success_criteria_met": False,
        "user_input_needed": False
    }
    
    config = {"configurable": {"thread_id": "debug_trace_1"}}
    
    step = 0
    async for event in graph.astream(state, config=config, stream_mode="values"):
        if "messages" in event:
            last_msg = event["messages"][-1]
            step += 1
            
            if isinstance(last_msg, ToolMessage):
                print(f"\n[STEP {step}] --- TOOL OUTPUT ({last_msg.name}) ---")
                preview = last_msg.content[:500].replace("\n", " ")
                print(f"CONTENT: {preview}...")
                if "unusual traffic" in last_msg.content.lower():
                    print("!!! ALERT: CAPTCHA DETECTED !!!")
            
            elif isinstance(last_msg, AIMessage):
                if last_msg.tool_calls:
                    print(f"\n[STEP {step}] ASSISTANT CALLS TOOL: {last_msg.tool_calls[0]['name']}")
                    print(f"ARGS: {last_msg.tool_calls[0]['args']}")
                else:
                    print(f"\n[STEP {step}] ASSISTANT SAYS: {last_msg.content}")

        if step > 20: 
            print("MAX STEPS REACHED")
            break

if __name__ == "__main__":
    asyncio.run(debug_raw_trace())
