"""LangGraph agent definition for coffee industry news digest"""

from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Dict, Any
from .nodes.news_retrieval import retrieve_coffee_news
from .nodes.output_formatting import format_output


class AgentState(TypedDict):
    """State structure for the agent"""

    news_items: List[Dict[str, Any]]
    news_sources: List[str]
    intel_sources: List[Dict[str, str]]
    report_path: str
    report_html_path: str


def create_coffee_agent() -> StateGraph:
    """
    Create and configure the coffee news digest agent
    """
    workflow = StateGraph(AgentState)

    workflow.add_node("retrieve_news", retrieve_coffee_news)
    workflow.add_node("format_output", format_output)

    workflow.set_entry_point("retrieve_news")
    workflow.add_edge("retrieve_news", "format_output")
    workflow.add_edge("format_output", END)

    return workflow.compile()

