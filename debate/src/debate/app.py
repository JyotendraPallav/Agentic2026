import gradio as gr
import os
import time
from debate.crew import Debate

def run_debate(motion):
    """
    Runs the debate crew with the given motion and returns the content
    of the generated markdown files.
    """
    yield "Initializing Debate...", "Waiting for Proposer...", "Waiting for Judge..."
    
    inputs = {
        'motion': motion,
    }
    
    # Ensure output directory exists (crewai should handle this, but good to be safe)
    os.makedirs("output", exist_ok=True)
    
    yield "Debating in progress... (This may take a minute)", "Debating in progress...", "Debating in progress..."
    
    # Run the crew
    try:
        Debate().crew().kickoff(inputs=inputs)
    except Exception as e:
        yield f"Error: {str(e)}", "", ""
        return

    # Read the output files
    def read_file_safe(path):
        try:
            with open(path, "r") as f:
                return f.read()
        except FileNotFoundError:
            return "File not found."

    propose_content = read_file_safe("output/propose.md")
    oppose_content = read_file_safe("output/oppose.md")
    decide_content = read_file_safe("output/decide.md")
    
    yield propose_content, oppose_content, decide_content

# Define the Gradio Interface
def launch_app():
    with gr.Blocks(title="AI Debate Crew") as demo:
        gr.Markdown("# 🤖 AI Debate Crew")
        gr.Markdown("Enter a motion below to start a debate between AI agents.")
        
        motion_input = gr.Textbox(label="Motion", placeholder="e.g., AI will replace programmers")
        submit_btn = gr.Button("Start Debate", variant="primary")
        
        with gr.Row():
            with gr.Column():
                gr.Markdown("## ✅ Proposer Argument")
                propose_output = gr.Markdown()
            
            with gr.Column():
                gr.Markdown("## ❌ Opposer Argument")
                oppose_output = gr.Markdown()
                
        with gr.Row():
            with gr.Column():
                gr.Markdown("## ⚖️ Judge's Decision")
                decide_output = gr.Markdown()

        submit_btn.click(
            fn=run_debate,
            inputs=motion_input,
            outputs=[propose_output, oppose_output, decide_output]
        )

    demo.launch(inbrowser=True)

if __name__ == "__main__":
    launch_app()
