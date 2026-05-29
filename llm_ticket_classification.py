from langgraph.graph import MessagesState, StateGraph, START, END
from langchain_core.messages import HumanMessage, AIMessage
from langchain_ollama import ChatOllama
from pydantic import BaseModel, Field
from typing import Literal

# 1. Define the structural matrix for ticket classification
class TicketAnalysisSchema(BaseModel):
    category: Literal["Billing", "Technical Support", "General Inquiry", "Account Security"] = Field(
        description="The target department best suited to resolve the user's issue."
    )
    sentiment: Literal["Angry", "Frustrated", "Neutral", "Happy"] = Field(
        description="The emotional state of the customer detected implicitly from the text."
    )
    urgency_level: Literal["Low", "Medium", "High", "CRITICAL"] = Field(
        description="The calculated operational priority based on emotional state and business risk."
    )
    summary_en: str = Field(
        description="A continuous one-sentence technical summary of the problem in English."
    )

# 2. Initialize the Local LLM (Ollama) and bind the structural mold
local_llm = ChatOllama(
    model="llama3.2:latest",
    temperature=0.0,
    base_url="http://localhost:11434"
    )
structured_router_llm = local_llm.with_structured_output(TicketAnalysisSchema)

pipeline = StateGraph(MessagesState)

# 3. [Node 1] The Intent & Sentiment Routing Node
def ticket_routing_agent_node(state: MessagesState):
    print("=== [Node 1] Running Autonomous Ticket Router Node ===")
    
    # Extract the full conversation history (The unstructured email text)
    conversation = state["messages"]
    
    # Invoke the structured model locally to extract the semantic essence
    structured_analysis = structured_router_llm.invoke(conversation)
    
    # Convert the Pydantic metadata into a standard message format for the state
    ai_message = AIMessage(content=str(structured_analysis.model_dump_json()))
    
    return {
        "messages": [ai_message]
    }

# 4. Construct the Directed Topology
pipeline.add_node("ticket_router", ticket_routing_agent_node)
pipeline.add_edge(START, "ticket_router")
pipeline.add_edge("ticket_router", END)

app = pipeline.compile()

# ========================================================
# 5. Injection of a Real Unstructured Customer Email
# ========================================================
# A complex, angry real-world message with no predefined metrics
customer_email = (
    "Customer Message: I am writing this because I am extremely furious! "
    "I tried to upgrade my subscription an hour ago, and your system deducted $50 from my credit card, "
    "but my account is still showing the free tier! Fix this immediately or I will file a bank chargeback!"
)

print("Ingesting customer ticket into the autonomous graph...")
result = app.invoke({
    "messages": [HumanMessage(content=customer_email)]
})

# 6. Display the final conversation history and the extracted JSON structure
print("\n=== Final Ticket Routing Analytics ===")
for msg in result["messages"]:
    print(f"[{type(msg).__name__}]: {msg.content}")