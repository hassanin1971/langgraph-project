from langgraph.graph import MessagesState, StateGraph, START, END
from langchain_core.messages import HumanMessage
from langchain_ollama import ChatOllama
from pydantic import BaseModel, Field

# 1. Define the desired final output structure using Pydantic
class CleanedDataSchema(BaseModel):
    name: str = Field(description="The cleaned and properly capitalized user name.")
    email: str = Field(description="The sanitized, lowercase, space-free email address.")
    country: str = Field(description="The standardized uppercase country name.")
    quality_score: float = Field(description="An independent data quality score from 0 to 100.")
    status: str = Field(description="Must be 'APPROVED' if quality_score >= 70, otherwise 'REJECTED'.")

# 2. Initialize Local LLM and bind the strict schema to it
local_llm = ChatOllama(
    model="llama3.2:latest",
    temperature=0.0,
    base_url="http://localhost:11434"
    )
# This forces the local LLM to structure its cognitive thoughts into our Pydantic schema
structured_llm = local_llm.with_structured_output(CleanedDataSchema)

pipeline = StateGraph(MessagesState)

# 3. [Node 1] The Controlled Autonomous AI Node
def structured_ai_node(state: MessagesState):
    print("=== [Node 1] Running Controlled Autonomous AI Node ===")
    
    current_messages = state["messages"]
    
    # Invoke the structured LLM. It will directly return an instance of CleanedDataSchema
    structured_response = structured_llm.invoke(current_messages)
    
    # For backend storage consistency, we convert the Pydantic object back into a standard message
    # behind the scenes, or we can store it directly. Here we wrap it in an AIMessage string representation.
    from langchain_core.messages import AIMessage
    ai_message = AIMessage(content=str(structured_response.model_dump_json()))
    
    return {
        "messages": [ai_message]
    }

# 4. Topology Configuration
pipeline.add_node("structured_ai", structured_ai_node)
pipeline.add_edge(START, "structured_ai")
pipeline.add_edge("structured_ai", END)

app = pipeline.compile()

# ========================================================
# 5. Ingesting Raw Data with No Instructions on HOW to clean
# ========================================================
raw_prompt = (
    "Extract and cleanse this packet based on your best judgment: "
    "name='   aHMeD aLi   ', email='  AHMED.ALI@eXample.COM  ', country='  egypt  '"
)

print("Invoking model with structural enforcement...")
result = app.invoke({
    "messages": [HumanMessage(content=raw_prompt)]
})

# 6. Harvest and display the clean structural result
print("\n=== Final Conversation History in State ===")
for msg in result["messages"]:
    print(f"[{type(msg).__name__}]: {msg.content}")