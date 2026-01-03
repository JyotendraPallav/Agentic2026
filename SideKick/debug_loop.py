import asyncio
import nest_asyncio
from Evalutor import graph
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

nest_asyncio.apply()

async def run_debug():
    print("Starting debug run for: 'Provide me USD/INR for today'")
    state = {
        "messages": [HumanMessage(content="Provide me USD/INR for today")],
        "success_criteria": "Accuracy",
        "feedback_on_work": None,
        "success_criteria_met": False,
        "user_input_needed": False
    }
    
    config = {"configurable": {"thread_id": "debug_thread_loop_1"}}
    
    print("--- Streaming Events ---")
    async for event in graph.astream(state, config=config, stream_mode="values"):
        if "messages" in event:
            last_msg = event["messages"][-1]
            role = "UNKNOWN"
            content = ""
            
            if isinstance(last_msg, HumanMessage):
                role = "USER"
                content = last_msg.content
            elif isinstance(last_msg, AIMessage):
                role = "ASSISTANT"
                content = last_msg.content
                if last_msg.tool_calls:
                    content += f" [TOOL CALLS: {len(last_msg.tool_calls)}]"
                    for tc in last_msg.tool_calls:
                        content += f"\n  - {tc['name']}: {tc['args']}"
            elif isinstance(last_msg, ToolMessage):
                role = "TOOL"
                content = last_msg.content[:200] + "..." if len(last_msg.content) > 200 else last_msg.content
            
            print(f"\n[{role}]: {content}")
            
            if role == "ASSISTANT" and "Evaluator Feedback" in content:
                 print("\n--- EVALUATOR INTERVENTION ---")

if __name__ == "__main__":
    asyncio.run(run_debug())
