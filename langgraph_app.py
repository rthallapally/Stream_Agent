# langgraph_app.py (node part only)
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END, add_messages
from langgraph.prebuilt import ToolNode
from typing import TypedDict, Annotated
from dotenv import load_dotenv
import os

load_dotenv()

class AgentState(TypedDict):
    messages: Annotated[list, add_messages]

tools = []
# (Optional: add Tavily only if key exists to avoid crashes)
if os.getenv("TAVILY_API_KEY"):
    from langchain_community.tools.tavily_search import TavilySearchResults
    tools = [TavilySearchResults(max_results=3)]
else:
    print("⚠️ No TAVILY_API_KEY — running without search tool.")

llm = ChatOpenAI(model="gpt-4o", streaming=True).bind_tools(tools=tools)

def model_node(state: AgentState):
    return {"messages": [llm.invoke(state["messages"])]}

def route_tool(state: AgentState):
    last = state["messages"][-1]
    return "tool_node" if hasattr(last, "tool_calls") and last.tool_calls else END

tool_node = ToolNode(tools=tools)

graph = StateGraph(AgentState)
graph.add_node("model", model_node)
graph.add_node("tool_node", tool_node)
graph.set_entry_point("model")
graph.add_conditional_edges("model", route_tool)
graph.add_edge("tool_node", "model")
compiled_graph = graph.compile()
