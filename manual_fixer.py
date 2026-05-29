from langgraph.graph import MessagesState, StateGraph, START, END
from langchain_core.messages import HumanMessage, AIMessage

# 1. Instantiate the Graph using the built-in MessagesState
# MessagesState automatically creates a central state with a 'messages' list channel.
pipeline = StateGraph(MessagesState)

# 2. [Node 1] The Smart AI Analyst Node
def ai_analyst_node(state: MessagesState):
    print("=== [Node 1] Running AI Analyst Node ===")
    
    # In MessagesState, we read the history of messages from the state
    message_history = state["messages"]
    
    # Get the latest message sent to the pipeline (The Raw Data Packet)
    latest_user_message = message_history[-1].content
    print(f"AI received raw packet for analysis: {latest_user_message}")
    
    # Simulated LLM Processing Logic:
    # In a real setup, we would invoke the model here: model.invoke(message_history)
    # The AI reads the data, sanitizes it textually, and appends its thoughts.
    ai_thought = (
        "Analysis Report:\n"
        "- Name '   aHMeD aLi   ' standardized to 'Ahmed Ali'.\n"
        "- Email verified and formatted to lowercase.\n"
        "- Country 'egypt' detected. Validation status: APPROVED."
    )
    
    # Return an AIMessage. The system will automatically APPEND this to the state list.
    return {
        "messages": [AIMessage(content=ai_thought)]
    }

# 3. Register the node and construct the topology
pipeline.add_node("analyst", ai_analyst_node)

pipeline.add_edge(START, "analyst")
pipeline.add_edge("analyst", END)

# 4. Compile the architecture
app = pipeline.compile()

# ========================================================
# 5. Ingest the Data via a HumanMessage (The Trigger)
# ========================================================
raw_data_string = "User data payload: Name=   aHMeD aLi   , Email=  AHMED.ALI@eXample.COM  , Country=  egypt"

print("Launching Agentic Messages Pipeline...")
# We seed the initial state with a list containing a HumanMessage
result = app.invoke({
    "messages": [HumanMessage(content=raw_data_string)]
})

# 6. Print the accumulated conversation history
print("\n=== Final Conversation History in State ===")
for msg in result["messages"]:
    print(f"[{type(msg).__name__}]: {msg.content}")