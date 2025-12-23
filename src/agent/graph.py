"""LangGraph agent for K8s events querying"""

from typing import TypedDict, Annotated, List
from operator import add

from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.graph.message import add_messages

from src.config import settings
from src.tools import all_tools


class AgentState(TypedDict):
    """State of the agent"""
    messages: Annotated[List[BaseMessage], add_messages]


class K8sEventsAgent:
    """LangGraph agent for querying K8s events"""
    
    def __init__(self):
        """Initialize the agent with LLM and tools"""
        
        # Initialize LLM based on provider
        if settings.llm_provider == "openai":
            self.llm = ChatOpenAI(
                model=settings.llm_model,
                api_key=settings.openai_api_key,
                temperature=0
            )
        elif settings.llm_provider == "anthropic":
            self.llm = ChatAnthropic(
                model=settings.llm_model,
                api_key=settings.anthropic_api_key,
                temperature=0
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {settings.llm_provider}")
        
        # Bind tools to LLM
        self.llm_with_tools = self.llm.bind_tools(all_tools)
        
        # Build the graph
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow"""
        
        # Create the graph
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("agent", self._call_model)
        workflow.add_node("tools", ToolNode(all_tools))
        
        # Set entry point
        workflow.set_entry_point("agent")
        
        # Add conditional edges
        workflow.add_conditional_edges(
            "agent",
            tools_condition,
            {
                "tools": "tools",
                END: END
            }
        )
        
        # Add edge from tools back to agent
        workflow.add_edge("tools", "agent")
        
        return workflow.compile()
    
    def _call_model(self, state: AgentState):
        """Call the LLM with the current state"""
        messages = state["messages"]
        response = self.llm_with_tools.invoke(messages)
        return {"messages": [response]}
    
    def query(self, user_query: str) -> str:
        """
        Process a user query about K8s events
        
        Args:
            user_query: Natural language question about cluster events
        
        Returns:
            Agent's response
        """
        # Create system message with context
        system_message = """You are an expert Kubernetes observability assistant. 
You have access to tools that can query a database of Kubernetes events.

When a user asks about cluster health, events, or resources:
1. Use the appropriate tools to gather information
2. Analyze the results
3. Provide clear, actionable insights

Available information:
- Event types: Normal, Warning, Error
- Event details: namespace, resource kind/name, reason, message, timestamp
- Time-based queries (default to last 24 hours)

Be concise and highlight critical issues first."""

        # Build initial state
        initial_state = {
            "messages": [
                HumanMessage(content=system_message),
                HumanMessage(content=user_query)
            ]
        }
        
        # Run the graph
        result = self.graph.invoke(initial_state)
        
        # Extract final answer
        final_message = result["messages"][-1]
        
        if isinstance(final_message, AIMessage):
            return final_message.content
        else:
            return str(final_message)
    
    async def aquery(self, user_query: str) -> str:
        """Async version of query"""
        # For now, just call sync version
        # TODO: Implement proper async support
        return self.query(user_query)


def create_agent() -> K8sEventsAgent:
    """Factory function to create an agent"""
    return K8sEventsAgent()
