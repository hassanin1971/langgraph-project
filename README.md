# 🤖 Autonomous Customer Support Ticket Router & Data Sanitizer

An advanced, edge-native, agentic data engineering pipeline built with **LangGraph**, **LangChain**, and **Ollama**. This system captures unstructured, multi-lingual, and high-emotional customer support emails, processes them using a local Large Language Model (LLM), extracts structural operational metadata, and dynamically routes critical tickets based on real-time sentiment analysis.

---

## 🏛️ Architecture & Philosophy

The philosophy of this pipeline transitions data engineering from deterministic, rigid `if/else` rules to **Semantic, Context-Aware Governance**. The architecture leverages a centralized state management flow to ensure historical tracking of system-agent interactions.

### The Lifecycle Flow
1. **Ingestion (`START`):** Captures unstructured, raw email strings into a unified `MessagesState`.
2. **Cognitive Analysis (`ticket_router`):** A local LLM parses the message, performs zero-shot semantic cleaning, and enforces a strict structural output schema using Pydantic.
3. **Dynamic Routing (`Conditional Edge`):** The graph reads the generated JSON metadata at runtime to calculate business risk and choose the next operational path.
4. **Escalation (`escalation`):** A dedicated node handles emergency actions (e.g., automated slack alerting) for frustrated/critical users before safely halting execution.

### Topology Tree (Terminal Printout)
```text
               +-----------+
               | __start__ |
               +-----------+
                     |
                     v
             +---------------+
             | ticket_router |
             +---------------+
              /               \
             /                 \
            v                   v
     +------------+       +-----------+
     | escalation |       |  __end__  |
     +------------+       +-----------+
           |
           v
     +------------+
     |  __end__  |
     +------------+


##⚡ Key Features
State-Driven Routing: Utilizing MessagesState with automated append-reducers to preserve communication logs.

Strict Structural Enforcement: Leverages Pydantic models to guarantee deterministic JSON output from probabilistic LLM outputs.

Edge-Native & Privacy-First: Powered completely by local inference through Ollama (llama3), ensuring zero external data leaks.

Adaptive Sentiment Analysis: Implicitly judges user urgency and threat levels (e.g., chargeback detection) without hardcoded pattern matching.

##🚀 Getting Started
1. Prerequisites
Ensure you have Python 3.10+ installed and the Ollama server running locally on your machine.

2. Download and Run the Local LLM

# Install Ollama from ollama.com, then pull the model
ollama pull llama3

## 3. Installation
Clone the repository and install the required structural dependencies:

git clone [https://github.com/your-username/autonomous-ticket-router.git](https://github.com/your-username/autonomous-ticket-router.git)
cd autonomous-ticket-router
pip install langgraph langchain_core langchain_ollama pydantic

## 4. Running the Pipeline
Execute the main pipeline script to observe the graph lifecycle in your terminal:

python main.py

## 🛠️ Code Structure & Implementation
The entire graph topology is compiled within a strict Directed Acyclic Graph (DAG) state-machine interface:

# The enforcement schema that governs the AI's cognitive output
class TicketAnalysisSchema(BaseModel):
    category: Literal["Billing", "Technical Support", "General Inquiry", "Account Security"]
    sentiment: Literal["Angry", "Frustrated", "Neutral", "Happy"]
    urgency_level: Literal["Low", "Medium", "High", "CRITICAL"]
    summary_en: str

## For the complete graph instantiation, compiler instructions, and conditional edge configuration, see main.py.

# 📈 Roadmap & Future Branches
Our technical progression is divided into three distinct evolutionary vectors:

[ ] Branch 1: The Persistence Layer: Integrate PostgreSQL/MongoDB connectors to save APPROVED structural packets automatically.

[ ] Branch 2: Human-in-the-Loop (HITL): Use LangGraph interrupts to halt execution on CRITICAL paths, allowing manual customer support reviews.

[ ] Branch 3: GraphRAG Enrichment: Connect vector databases to dynamically feed historical company knowledge bases to the routing node.

# 📄 License
This project is licensed under the MIT License - see the LICENSE file for details.


