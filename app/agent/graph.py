"""构建 Agent 状态图"""
from langgraph.graph import StateGraph, END
from app.agent.state import AgentState
from app.agent.nodes import plan_node, act_node, observe_node, reflect_node, should_continue


def build_agent_graph():
    g = StateGraph(AgentState)
    g.add_node("plan", plan_node)
    g.add_node("act", act_node)
    g.add_node("observe", observe_node)
    g.add_node("reflect", reflect_node)
    g.set_entry_point("plan")
    g.add_edge("plan", "act")
    g.add_edge("act", "observe")
    g.add_edge("observe", "reflect")
    g.add_conditional_edges("reflect", should_continue, {
        "continue": "plan",
        "end": END,
        "human": END,
    })
    return g.compile()