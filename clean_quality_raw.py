from langgraph.graph import StateGraph, START, END
from typing import TypedDict

# 1. Define the engineering schema for the data state
class DataPipelineState(TypedDict):
    raw_data: dict          # Incoming raw data from external source
    clean_data: dict        # Data after transformation and cleansing
    quality_score: float    # Numerical score evaluated by the quality node
    status: str             # Pipeline stage indicator: "PENDING", "PROCESSED", "APPROVED", "REJECTED"

# 2. Instantiate the Data Engineering State Graph
pipeline = StateGraph(DataPipelineState)

# 3. [Node 1] Define the data cleansing logic
def clean_data_node(state: DataPipelineState):
    print("=== [Node 1] Running Cleansing Node ===")
    
    # Extract the raw dictionary from the centralized state
    raw = state["raw_data"]
    
    # Apply data engineering sanitization techniques
    cleaned_name = raw.get("name", "").strip().title()
    cleaned_email = raw.get("email", "").strip().lower()
    cleaned_country = raw.get("country", "").strip().upper()
    
    clean_dict = {
        "name": cleaned_name,
        "email": cleaned_email,
        "country": cleaned_country
    }
    
    # Return the partial update to mutation coordinator
    return {
        "clean_data": clean_dict,
        "status": "PROCESSED"
    }

# 4. [Node 2] Define the quality evaluation and gatekeeping logic
def validate_quality_node(state: DataPipelineState):
    print("=== [Node 2] Running Quality Validation Node ===")
    
    # Read the sanitized data produced by Node 1
    clean = state["clean_data"]
    
    # Initialize rule-based grading system
    score = 100.0
    
    # Rule 1: Email must contain the standard "@" symbol
    if "@" not in clean["email"]:
        score -= 50.0
        
    # Rule 2: Name must be structurally valid (at least 2 characters)
    if len(clean["name"]) < 2:
        score -= 30.0
        
    # Rule 3: Country must comply with ISO 3-letter standard (e.g., EGY, USA)
    if len(clean["country"]) != 3:
        score -= 20.0

    # Determine execution destiny based on the accumulated score
    final_status = "APPROVED" if score >= 70 else "REJECTED"
    
    # Return final evaluation metrics to the state
    return {
        "quality_score": score,
        "status": final_status
    }

# 5. Register nodes within the graph topology
pipeline.add_node("clean_data", clean_data_node)
pipeline.add_node("validate_quality", validate_quality_node)

# 6. Establish directed acyclic edges (Causality Flow)
pipeline.add_edge(START, "clean_data")
pipeline.add_edge("clean_data", "validate_quality")
pipeline.add_edge("validate_quality", END)

# 7. Compile the architecture into an executable state machine
app = pipeline.compile()

# 8. Define the mock un-sanitized data packet
input_raw_data = {
    "name": "   aHMeD aLi   ",
    "email": "  AHMED.ALI@eXample.COM  ",
    "country": "  egypt  "
}

# 9. Ingest data and spark graph execution lifecycle
print("Launching Pipeline...")
result = app.invoke({"raw_data": input_raw_data})

# 10. Harvest and print final architectural outcomes
print("\n=== Final Result in State ===")
print("Raw Data Entered: ", result["raw_data"])
print("Clean Data Produced:", result["clean_data"])
print("Quality Score:      ", result["quality_score"], "/ 100")
print("Pipeline Status:    ", result["status"])