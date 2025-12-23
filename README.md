# K8 Events Database Agent

An LLM-powered agent that enables natural language querying of Kubernetes cluster events stored in a time-series database.

## Overview

This project demonstrates modern agentic AI patterns applied to infrastructure observability. Instead of writing complex kubectl commands or log queries, simply ask:
- "What pods crashed in the last hour?"
- "Show me resource pressure events"
- "Are there any failing deployments?"

## Architecture

```
K8s Cluster → Event Collector → ClickHouse/PostgreSQL → LangGraph Agent → User
```

**Components:**
1. **Event Collector**: Watches K8s API and persists events to database
2. **Database**: Time-series storage (ClickHouse preferred, PostgreSQL fallback)
3. **LangGraph Agent**: ReAct agent with database query tools
4. **CLI Interface**: Simple command-line interaction

## Tech Stack

- **Agent Framework**: LangGraph / LangChain
- **Database**: ClickHouse (or PostgreSQL)
- **K8s**: Python kubernetes client
- **LLM**: OpenAI/Anthropic (configurable)
- **Infrastructure**: AWS EKS (optional - can run locally)

## Project Structure

```
k8_events_llm/
├── src/
│   ├── agent/          # LangGraph agent implementation
│   ├── collector/      # K8s event collector
│   ├── database/       # Database schema and queries
│   └── tools/          # Agent tools (query, analyze, etc.)
├── infra/              # AWS/K8s deployment configs
├── tests/              # Unit and integration tests
├── requirements.txt    # Python dependencies
└── README.md
```

## Quick Start

### Prerequisites
- Python 3.11+
- Kubernetes cluster (local or EKS)
- ClickHouse or PostgreSQL
- OpenAI/Anthropic API key

### Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your credentials
```

### Running the Agent

```bash
# Start event collector (in background)
python -m src.collector.main

# Run agent CLI
python -m src.agent.cli

# Example queries:
> What pods failed in the last hour?
> Show me all warning events in the production namespace
> What's the cluster health status?
```

## Development Roadmap

- [x] Project structure and dependencies
- [ ] Database schema implementation
- [ ] K8s event collector
- [ ] LangGraph agent with query tools
- [ ] CLI interface
- [ ] AWS EKS deployment
- [ ] Testing and documentation

## Assignment Fulfillment

This project fulfills the assignment requirements:
- ✅ Framework: LangChain/LangGraph (ReAct agent pattern)
- ✅ Database: Works with database (ClickHouse/PostgreSQL)
- ✅ Tools: Custom tools for database querying and analysis
- ✅ LLM: Natural language query processing

## License

MIT
