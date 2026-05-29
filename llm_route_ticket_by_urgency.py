import json
from langgraph.graph import MessagesState, StateGraph, START, END
from langchain_core.messages import HumanMessage, AIMessage
from langchain_ollama import ChatOllama
from pydantic import BaseModel, Field
from typing import Literal

# 1. Structured Schema Definition
class TicketAnalysisSchema(BaseModel):
    category: Literal["Billing", "Technical Support", "General Inquiry", "Account Security"]
    sentiment: Literal["Angry", "Frustrated", "Neutral", "Happy"]
    urgency_level: Literal["Low", "Medium", "High", "CRITICAL"]
    summary_en: str

# 2. Initialize Structured Local LLM
local_llm = ChatOllama(
    model="llama3.2:latest",
    temperature=0.0,
    base_url="http://localhost:11434"
    )
structured_router_llm = local_llm.with_structured_output(TicketAnalysisSchema)

pipeline = StateGraph(MessagesState)

# 3. Node 1: AI Router Node
def ticket_routing_agent_node(state: MessagesState):
    print("=== [Node 1] Running Autonomous Ticket Router Node ===")
    conversation = state["messages"]
    structured_analysis = structured_router_llm.invoke(conversation)
    
    # Store the JSON string inside the AIMessage content field
    ai_message = AIMessage(content=str(structured_analysis.model_dump_json()))
    return {"messages": [ai_message]}

# ========================================================
# 4. New Node 2: Escalation Node (For Emergency Handling)
# ========================================================
def emergency_escalation_node(state: MessagesState):
    print("=== [Node 2] Running Emergency Escalation Node ===")
    
    # Extract the AI Router's JSON output from the message history
    router_output_json = json.loads(state["messages"][-1].content)
    
    # Simulate taking an immediate operational action (e.g., Slack Alert, Email Draft)
    print("\n!!! [SYSTEM ALERT] !!!")
    print(f"CRITICAL TICKET DETECTED IN [{router_output_json['category']}] DEPARTMENT.")
    print(f"REASON: Customer is {router_output_json['sentiment']}. Action required immediately.")
    print(f"TECHNICAL SUMMARY: {router_output_json['summary_en']}\n")
    
    return {} # Action node, no further state changes needed here

# ========================================================
# 5. Routing Logic: Inspecting JSON Attributes inside State
# ========================================================
def route_ticket_by_urgency(state: MessagesState):
    # Peek into the latest message (The AI's JSON output)
    latest_message_content = state["messages"][-1].content
    
    # Parse the string into a python dictionary to read fields
    analysis_result = json.loads(latest_message_content)
    
    # Decouple path execution based on internal JSON logic
    if analysis_result["urgency_level"] == "CRITICAL" or analysis_result["sentiment"] == "Angry":
        return "emergency_path"
    else:
        return "normal_path"

# 6. Graph Registration and Edge Topology
pipeline.add_node("ticket_router", ticket_routing_agent_node)
pipeline.add_node("escalation", emergency_escalation_node)

pipeline.add_edge(START, "ticket_router")

# Inject the conditional routing node based on the AI's internal JSON metrics
pipeline.add_conditional_edges(
    "ticket_router",
    route_ticket_by_urgency,
    {
        "emergency_path": "escalation", # Route to emergency node if criteria matches
        "normal_path": END             # Route to END if ticket is peaceful/low risk
    }
)

# Connect the emergency node back to END to finish safely
pipeline.add_edge("escalation", END)

app = pipeline.compile()

# ========================================================
# 7. Execution with the Furious Customer Ticket
# ========================================================
customer_email = (
    "Customer Message: I am writing this because I am extremely furious! "
    "I tried to upgrade my subscription an hour ago, and your system deducted $50 from my credit card, "
    "but my account is still showing the free tier! Fix this immediately or I will file a bank chargeback!"
)

print("Launching Intelligent Sentiment-Driven Pipeline...")
result = app.invoke({
    "messages": [HumanMessage(content=customer_email)]
})