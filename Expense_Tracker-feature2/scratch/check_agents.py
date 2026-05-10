
import os
import importlib
import sys

# Add backend to path
sys.path.append(os.path.abspath(os.path.join(os.getcwd(), 'backend')))

def get_agent(module_path, class_name):
    try:
        module = importlib.import_module(module_path)
        return getattr(module, class_name)()
    except Exception as e:
        print(f"FAILED to initialize {class_name} from {module_path}: {e}")
        return None

print("Checking Agent Initialization...")
agents = {}
agents["ocr"] = get_agent("agents.ocr_agent", "OCRAgent")
agents["llm"] = get_agent("agents.llm_agent", "ExtractionAgent")
agents["analysis"] = get_agent("agents.analysis_agent", "AnalysisAgent")
agents["chat"] = get_agent("agents.chat_agent", "ChatAgent")

for name, agent in agents.items():
    if agent:
        print(f"SUCCESS: {name} agent is ready.")
    else:
        print(f"FAILURE: {name} agent is missing.")
