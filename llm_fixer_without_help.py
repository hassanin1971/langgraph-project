from langgraph.graph import MessagesState, StateGraph, START, END
from langchain_core.messages import HumanMessage
from langchain_ollama import ChatOllama

# 1. Initialize Local LLM
local_llm = ChatOllama(
    model="llama3.2:latest",
    temperature=0.0,
    base_url="http://localhost:11434"
    )

pipeline = StateGraph(MessagesState)

# 2. [Node 1] The Fully Autonomous Node (Zero Instructions)
def autonomous_ai_node(state: MessagesState):
    print("=== [Node 1] Running Fully Autonomous AI Node ===")
    
    # We do NOT create any SystemMessage with specific rules anymore.
    # We pass the message history (which only contains the raw dirty data) straight to the LLM.
    current_messages = state["messages"]
    
    # Invoke the model directly using its pure baseline knowledge
    ai_response = local_llm.invoke(current_messages)
    
    return {
        "messages": [ai_response]
    }

# 3. Graph Construction
pipeline.add_node("autonomous_ai", autonomous_ai_node)
pipeline.add_edge(START, "autonomous_ai")
pipeline.add_edge("autonomous_ai", END)

app = pipeline.compile()

# ========================================================
# 4. Ingesting Raw Data with a Simple Prompt
# ========================================================
# We just give it the data and ask it to clean it generally, without explaining HOW.
raw_prompt = (
    "Please clean and standardize this user data packet, and output the clean version: "
    "name='   aHMeD aLi   ', email='  AHMED.ALI@eXample.COM  ', country='  egypt  ', age=hassan, phone=12458the"
)

print("Testing the LLM's independent capabilities...")
result = app.invoke({
    "messages": [HumanMessage(content=raw_prompt)]
})

# 5. Output the result to inspect the LLM's independent judgment
print("\n=== Final Conversation History ===")
for msg in result["messages"]:
    print(f"[{type(msg).__name__}]: {msg.content}")