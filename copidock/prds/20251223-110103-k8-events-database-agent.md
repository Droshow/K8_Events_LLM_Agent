---
prd_id: prd-20251223-110103
version: v1
created_at: 2025-12-23T11:01:03.182588Z
project_name: "K8_events_database_agent"
thread_id: 895e0d3e-f900-47f8-90d0-aff789f87309
repo: k8_events_llm
branch: main
focus: "Agentic LLM to read a database that perists K8 events, so the user can immediately check in native language - it's a demo showcase project."
output: "Working LLM agentic that reads database. Infra setup in AWS, can be EKS something public, trying to be a frinctionless as possible - K8 public easy access and etc, lite infra, ideally set in terraform."
constraints: "Good practices around EKS, DB sutiable for K8 events, would prefer something innovative like clickhouse if possible but keep things lite."

---

# PRD: K8_events_database_agent

## Executive Summary

The K8 Events Database Agent is a demonstration project that bridges the gap between Kubernetes cluster operations and natural language understanding. By combining a time-series database (ClickHouse preferred) with an LLM-powered agent framework (LangGraph/LangChain), this system enables DevOps engineers and operators to query cluster health status using conversational language instead of complex kubectl commands or log aggregation queries.

**Core Value Proposition**: Ask "What pods crashed in the last hour?" or "Show me resource pressure events" in plain language, get instant insights from your K8s event stream.

**Target Outcome**: A working demo running on AWS EKS that showcases modern agentic AI patterns applied to infrastructure observability - suitable for technical presentations and assignment fulfillment.

## Operator Instructions

You are a **AI Solution Architect** setting up a new project.

**Primary Focus**: Agentic LLM to read a database that perists K8 events, so the user can immediately check in native language

### Guidelines

**Do:**

- ✅ Use LangGraph's ReAct agent pattern for tool-based reasoning
- ✅ Design the database schema for time-series K8s events (timestamp, namespace, pod, event type, message)
- ✅ Implement SQL generation as a LangChain tool that the agent can invoke
- ✅ Use ClickHouse for optimal time-series query performance (fallback to PostgreSQL RDS if needed)
- ✅ Deploy the event collector as a K8s DaemonSet or use kubectl watch API
- ✅ Expose the agent via simple CLI or REST API for demo purposes
- ✅ Include example queries in documentation ("show error events", "pod restarts in last 24h")
- ✅ Use EKS best practices: node groups, IAM roles for service accounts, VPC configuration
- ✅ Keep the codebase clean and well-documented for showcase purposes
- ✅ Add basic error handling for agent hallucinations and invalid SQL generation

**Don't:**

- ❌ Don't over-engineer with complex multi-agent orchestration (keep it simple)
- ❌ Don't implement authentication/authorization for the demo (focus on core functionality)
- ❌ Don't build a full UI - CLI or basic API is sufficient for demonstration
- ❌ Don't optimize for production-scale event volumes (demo-ready is enough)
- ❌ Don't use proprietary LLM APIs without fallback (support local models via Ollama)
- ❌ Don't store sensitive cluster data without encryption (use AWS KMS if persisting credentials)
- ❌ Don't ignore LLM cost implications (add request limits or use smaller models)
- ❌ Don't deploy without resource limits on K8s pods (prevent runaway costs)
- ❌ Don't skip the database connection pooling (ClickHouse can handle it, but be safe)
- ❌ Don't forget to document the assignment fulfillment mapping in README

### Tasks for This Session

**Phase 1: Foundation (Session 1 - 3-4 hours)**
- [ ] Set up AWS EKS cluster with eksctl or Terraform
- [ ] Deploy ClickHouse on K8s (using Helm chart) or provision RDS PostgreSQL
- [ ] Create database schema for K8s events (timestamp, namespace, resource, event_type, reason, message)
- [ ] Build event collector script (Python + K8s client library)
- [ ] Test event ingestion pipeline

**Phase 2: Agent Development (Session 2 - 4-5 hours)**
- [ ] Initialize LangGraph/LangChain project structure
- [ ] Implement database query tool (converts natural language → SQL)
- [ ] Build ReAct agent with tools: [query_events, list_namespaces, get_event_stats]
- [ ] Add prompt engineering for K8s domain context
- [ ] Test agent with sample queries

**Phase 3: Integration & Demo (Session 3 - 2-3 hours)**
- [ ] Create CLI interface for agent interaction
- [ ] Add example queries and expected outputs to README
- [ ] Deploy agent to EKS (optional, can run locally)
- [ ] Record demo video or prepare live demo script
- [ ] Document assignment fulfillment (framework choice, tools, DB interaction)

### Expected Outputs
Working LLM agentic that reads database. Infra setup in AWS, can be EKS something public, trying to be a frinctionless as possible.

### Risk Factors

**🔴 High Risk**
- **LLM Hallucination**: Agent may generate invalid SQL or misinterpret queries
  - *Mitigation*: SQL validation layer, example-based few-shot prompting
- **AWS Costs**: EKS + database costs can escalate quickly
  - *Mitigation*: Use t3.small nodes, set up billing alerts, tear down after demo

**🟡 Medium Risk**
- **ClickHouse Learning Curve**: Team may be unfamiliar with ClickHouse specifics
  - *Mitigation*: Start with PostgreSQL, migrate to ClickHouse if time permits
- **K8s Event Volume**: High-traffic clusters generate massive event streams
  - *Mitigation*: Add event filtering, retention policies, sampling for demo

**🟢 Low Risk**
- **LangGraph Integration**: Relatively new framework, documentation may be sparse
  - *Mitigation*: Use LangChain as fallback, active community support exists

---


This is a greenfield project - comprehensive template guidance provided.

## Decisions & Constraints

**Project Requirements**:  Good practices around EKS, DB sutiable for K8 events, would prefer something innovative like clickhouse if possible but can 

## Technical Approach

### Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                       AWS EKS Cluster                        │
│  ┌────────────────┐         ┌──────────────────┐           │
│  │  Event         │         │   ClickHouse     │           │
│  │  Collector     │────────▶│   (Time-Series   │           │
│  │  (DaemonSet)   │  writes │    Database)     │           │
│  └────────────────┘         └──────────────────┘           │
│         │                            ▲                      │
│         │ watches K8s API            │ queries              │
│         ▼                            │                      │
│  ┌────────────────────────────────────┐                    │
│  │     Kubernetes API Server          │                    │
│  └────────────────────────────────────┘                    │
└─────────────────────────────────────────────────────────────┘
                                         │
                                         │ SQL queries
                                         ▼
                            ┌──────────────────────┐
                            │   LangGraph Agent    │
                            │  ┌────────────────┐  │
                            │  │  LLM (OpenAI/  │  │
                            │  │   Anthropic)   │  │
                            │  └────────────────┘  │
                            │  ┌────────────────┐  │
                            │  │  Tools:        │  │
                            │  │  - query_db    │  │
                            │  │  - analyze     │  │
                            │  └────────────────┘  │
                            └──────────────────────┘
                                         │
                                         ▼
                                 User (CLI/API)
```

### Technology Stack

**Infrastructure**
- AWS EKS (Kubernetes 1.28+)
- ClickHouse (via Helm chart) or Amazon RDS PostgreSQL
- AWS VPC with public/private subnets

**Backend & Agent**
- Python 3.11+
- LangGraph (primary) or LangChain (fallback)
- LangChain Community tools for SQL
- Kubernetes Python client

**Database Schema**
```sql
CREATE TABLE k8s_events (
    timestamp DateTime64(3),
    cluster_name String,
    namespace String,
    resource_kind String,
    resource_name String,
    event_type String,  -- Normal, Warning, Error
    reason String,
    message String,
    first_seen DateTime64(3),
    count UInt32,
    INDEX idx_timestamp timestamp TYPE minmax GRANULARITY 3,
    INDEX idx_namespace namespace TYPE set(100) GRANULARITY 1
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(timestamp)
ORDER BY (timestamp, namespace, resource_name);
```

### Agent Tool Design

**Tool 1: query_events**
- Input: Natural language query
- Process: Convert to SQL using LLM → Execute → Format results
- Output: Human-readable event summary

**Tool 2: get_cluster_health**
- Input: Time range (optional)
- Process: Aggregate error/warning events by namespace
- Output: Health score + problematic namespaces

**Tool 3: explain_event**
- Input: Event ID or pattern
- Process: Retrieve similar events + LLM explanation
- Output: Root cause suggestions

### LangGraph Flow

```python
from langgraph.graph import StateGraph
from langchain.agents import create_react_agent

# Define agent state
class AgentState(TypedDict):
    messages: List[BaseMessage]
    query: str
    sql: Optional[str]
    results: Optional[List[Dict]]
    
# Create graph
graph = StateGraph(AgentState)
graph.add_node("understand_query", parse_user_intent)
graph.add_node("generate_sql", create_sql_from_intent)
graph.add_node("execute_query", run_database_query)
graph.add_node("format_response", humanize_results)

# Define edges
graph.set_entry_point("understand_query")
graph.add_edge("understand_query", "generate_sql")
graph.add_edge("generate_sql", "execute_query")
graph.add_edge("execute_query", "format_response")
```

## Initial Setup Priorities
1. **Architecture Design**: Define system boundaries and component interactions
2. **Technology Selection**: Choose appropriate frameworks and databases
3. **Environment Setup**: Configure development and deployment environments
4. **Foundation Code**: Create project structure and basic scaffolding

Template-based questions and considerations provided.

## 📋 AI-Generated Implementation Tasks

_These tasks were generated by AI based on your PRD context_


**🔴 General**

1. [ ] Task 1.1: AWS Account and EKS Cluster Setup** (30 minutes)
2. [ ] Description: Set up an AWS account if not already available. Create an Elastic Kubernetes Service (EKS) cluster to host the application.
3. [ ] Dependencies: None
4. [ ] Task 1.2: Install and Configure kubectl** (15 minutes)
5. [ ] Description: Install kubectl on your local machine to interact with the Kubernetes cluster and ensure it's configured to communicate with the newly created EKS cluster.
6. [ ] Dependencies: Task 1.1
7. [ ] Task 1.3: Database Selection and Deployment** (45 minutes)
8. [ ] Description: Choose a suitable database for storing Kubernetes events, considering the innovative aspect, like ClickHouse. Deploy it within the EKS environment.
9. [ ] Dependencies: Task 1.1
10. [ ] Task 2.1: Scaffold the Application** (20 minutes)
11. [ ] Description: Create the basic structure for the LLM-based application, including placeholder code for database interaction and natural language processing.
12. [ ] Dependencies: Task 1.1, Task 1.3
13. [ ] Task 2.2: Develop Database Schema for K8s Events** (20 minutes)
14. [ ] Description: Design and implement the database schema suitable for efficiently storing and querying Kubernetes events.
15. [ ] Dependencies: Task 1.3
16. [ ] Task 2.3: API for Database Interaction** (20 minutes)
17. [ ] Description: Develop an API layer for the application that abstracts database interactions, enabling CRUD operations on Kubernetes events.
18. [ ] Dependencies: Task 2.2
19. [ ] Task 3.1: Integrate LLM for Natural Language Processing** (30 minutes)
20. [ ] Description: Integrate a Large Language Model (LLM) library or API to process natural language queries and translate them into database queries.
21. [ ] Dependencies: Task 2.1
22. [ ] Task 3.2: Develop Query Translation Logic** (30 minutes)
23. [ ] Description: Implement the logic to translate natural language queries into database-specific queries, leveraging the LLM's capabilities.
24. [ ] Dependencies: Task 3.1
25. [ ] Task 3.3: Testing and Validation** (30 minutes)
26. [ ] Description: Conduct thorough testing to ensure the application accurately interprets natural language queries and retrieves the correct Kubernetes event data from the database.
27. [ ] Dependencies: Task 3.2
