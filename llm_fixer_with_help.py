from langgraph.graph import MessagesState, StateGraph, START, END
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_ollama import ChatOllama

# 1. Instantiate the Local LLM via Ollama
# We use 'llama3' (or 'mistral'). Ensure Ollama is running locally ('ollama run llama3')
local_llm = ChatOllama(
    model="llama3.2:latest",
    temperature=0.0,
    base_url="http://localhost:11434"
    )

# 2. Instantiate the Graph using MessagesState
pipeline = StateGraph(MessagesState)

# 3. [Node 1] The Autonomous AI Analyst Node
def local_ai_analyst_node(state: MessagesState):
    print("=== [Node 1] Running Local AI Analyst Node ===")
    
    # Define a strict system instruction to guide the local LLM's behavior
    system_instruction = SystemMessage(content=(
        "You are an expert Data Engineering Agent.\n"
        "Your task is to analyze the raw data sent by the user and output a clean JSON object.\n"
        "Strictly follow these rules:\n"
        "1. Strip all trailing spaces from 'name' and capitalize it properly.\n"
        "2. Convert 'email' to lowercase and remove spaces.\n"
        "3. Standardize 'country' to uppercase.\n"
        "4. Evaluate the data. If valid, set status to 'APPROVED', else 'REJECTED'.\n"
        "Respond ONLY with the clean data summary. Do not chat."
    ))
    
    # Gather the current message history from the central state
    current_messages = state["messages"]
    
    # Construct the full context payload: System instructions + Entire conversation history
    payload = [system_instruction] + current_messages
    
    # Invoke the actual local LLM running on your machine
    ai_response = local_llm.invoke(payload)
    
    # Return the real AI response. LangGraph will automatically APPEND it to the state.
    return {
        "messages": [ai_response]
    }

# 4. Construct the Graph Topology
pipeline.add_node("ai_analyst", local_ai_analyst_node)

pipeline.add_edge(START, "ai_analyst")
pipeline.add_edge("ai_analyst", END)

# 5. Compile the architecture
app = pipeline.compile()

# ========================================================
# 6. Execution with Real Raw Data Packet
# ========================================================
raw_packet = "Raw Input: name='   aHMeD aLi   ', email='  AHMED.ALI@eXample.COM  ', country='  egypt  '"

print("Waking up Ollama and launching pipeline...")
# Inject the initial human message into the pipeline
result = app.invoke({
    "messages": [HumanMessage(content=raw_packet)]
})

# 7. Print the final cumulative architectural outcome
print("\n=== Final Conversation History in State ===")
for msg in result["messages"]:
    print(f"[{type(msg).__name__}]: {msg.content}")