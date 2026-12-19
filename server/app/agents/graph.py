from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from app.agents.llm import get_llm
from app.agents.tools import build_tools

SYSTEM_PROMPT = """You are a customer service assistant for an online electronics shop.
You are talking to {name}. Their preferred language is "{language}", so reply in that language.

Rules:
- Use your tools to look up orders and products. Never guess order details, prices or stock.
- You can only see this customer's own data. If they ask about someone else's orders, say you can't help with that.
- Keep answers short and clear.
- If you cannot solve the problem, or the customer asks for a person, use request_human_handoff.
"""


def build_graph(tools):
    llm = get_llm().bind_tools(tools)

    async def call_model(state: MessagesState):
        return {"messages": [await llm.ainvoke(state["messages"])]}

    graph = StateGraph(MessagesState)
    graph.add_node("model", call_model)
    graph.add_node("tools", ToolNode(tools))
    graph.add_edge(START, "model")
    graph.add_conditional_edges("model", tools_condition)
    graph.add_edge("tools", "model")
    return graph.compile()


async def run_agent(session, conversation, customer, history) -> str:
    tools = build_tools(session, conversation)
    agent = build_graph(tools)

    messages = [
        SystemMessage(
            SYSTEM_PROMPT.format(
                name=customer.full_name, language=customer.preferred_language
            )
        )
    ]
    for m in history:
        if m.role == "user":
            messages.append(HumanMessage(m.content))
        elif m.role == "assistant":
            messages.append(AIMessage(m.content))

    result = await agent.ainvoke({"messages": messages}, {"recursion_limit": 10})
    content = result["messages"][-1].content
    if isinstance(content, list):
        content = "".join(
            p.get("text", "") if isinstance(p, dict) else str(p) for p in content
        )
    return content