from langgraph.graph  import StateGraph,MessagesState, START, END
from langchain_core.messages import SystemMessage, HumanMessage, RemoveMessage
from langchain.chat_models import init_chat_model
from typing_extensions import Literal
from langgraph.checkpoint.memory import MemorySaver
from dotenv import load_dotenv

load_dotenv()

class AgentState(MessagesState):
    language: str = "en"
    name: str = ""
    summary: str = ""


model = init_chat_model("google_genai:gemini-2.5-flash-lite")
graph = StateGraph(AgentState)



def greet_and_select_language(state:AgentState):
    pass

def ask_name(state:AgentState):
    pass


def llm_response(state:AgentState):
    summary = state.get("summary","")

    if summary:
        system_message = f"Summary of conversation earlier: {summary}"

        messages = [SystemMessage(content=system_message)] + state["messages"]
    else:
        messages = state["messages"]


    response = model.invoke(messages)
    
    return {"messages":response}

def summarize_conversation(state:AgentState):
    summary = state.get("summary","")

    if summary:
        summary_message = (
            f"This is summaey of the conversation of earlier: {summary} \n\n"
            "Please update the summary with the new information from the conversation."

        )
    else:
        summary_message = "Please provide a brief summary of the conversation so far."

    messages = state["messages"] + [HumanMessage(content=summary_message)]
    response = model.invoke(messages)

    # delete all but last 5 messages
    delete_messages = [RemoveMessage(id=m.id) for m in state['messages']][:-5]
    return {
        "summary":response.content,
        "messages":delete_messages
    }


def should_continue(state:AgentState)-> Literal["summarize_conversation",END]:
    """
    Return the next node to execute.
    """
    messages = state["messages"]

    if len(messages) > 5:
        return "summarize_conversation"

    return END


# graph.add_node(greet_and_select_language)
graph.add_node("conversation",llm_response)
graph.add_node(summarize_conversation)

graph.add_edge(START,"conversation")
graph.add_conditional_edges("conversation",should_continue)
graph.add_edge("conversation",END)


#compile
memory = MemorySaver()
graph = graph.compile(checkpointer=memory)

# Save graph visualization to a PNG file instead of using IPython display
png_bytes = graph.get_graph().draw_mermaid_png()
with open("graph.png", "wb") as f:
    f.write(png_bytes)
print("Saved graph visualization to graph.png")

