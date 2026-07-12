from assignment_chat.main import get_graph
from langchain_core.messages import HumanMessage, AIMessage
import gradio as gr
from dotenv import load_dotenv
from utils.logger import get_logger


_logs = get_logger(__name__)

load_dotenv(".env")
load_dotenv(".secrets")


# Build LangGraph application
llm = get_graph()


def assignment_chat(message: str, history: list[dict]) -> str:
    """
    Handles chat messages and maintains conversation history.
    """

    langchain_messages = []

    llm_calls = 0

    _logs.debug(f"History: {history}")


    # Convert Gradio messages into LangChain messages
    for msg in history:

        if msg["role"] == "user":
            langchain_messages.append(
                HumanMessage(content=msg["content"])
            )

        elif msg["role"] == "assistant":
            langchain_messages.append(
                AIMessage(content=msg["content"])
            )
            llm_calls += 1


    # Add newest user message
    langchain_messages.append(
        HumanMessage(content=message)
    )


    # Keep recent memory only
    langchain_messages = langchain_messages[-12:]


    state = {
        "messages": langchain_messages,
        "llm_calls": llm_calls
    }


    response = llm.invoke(state)


    return response["messages"][-1].content



chat = gr.ChatInterface(
    fn=assignment_chat
)


if __name__ == "__main__":

    _logs.info("Starting Assignment Chat App...")

    chat.launch()

