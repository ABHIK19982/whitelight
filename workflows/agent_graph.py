from langgraph.graph import StateGraph, END
from nodes import planner_node, router_node, route_decision, qna_llm, executor_node, evaluator_node, stop_check, \
    summarization_check
from utils.commons import read_config
from langgraph.checkpoint.memory import InMemorySaver
from schemas import AgentState
from tools import register_tool

checkpointer = InMemorySaver()
def build_graph():
    register_tool()
    workflow = StateGraph(AgentState)
    workflow.add_node("summarization", summarization_check)
    workflow.add_node("router", router_node)
    workflow.add_edge("summarization","router")
    workflow.add_conditional_edges("router", lambda s: route_decision(s))
    workflow.add_node("planner", planner_node)
    workflow.add_node("direct_llm", qna_llm)
    workflow.add_node('executor',executor_node)
    workflow.add_node('evaluator', evaluator_node)

    workflow.add_edge('planner', 'executor')
    workflow.add_edge('executor','evaluator')

    workflow.add_conditional_edges("direct_llm", stop_check)
    workflow.add_conditional_edges("evaluator", stop_check)

    workflow.set_entry_point("router")
    return workflow.compile(checkpointer = checkpointer)

