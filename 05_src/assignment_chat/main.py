from langgraph.graph import (
    StateGraph,
    MessagesState,
    START
)

from langchain_core.messages import AIMessage
from assignment_chat.prompts import return_instructions
from dotenv import load_dotenv
import os
from langgraph.prebuilt.tool_node import ToolNode, tools_condition
from assignment_chat.tools import search_books, convert_currency
from assignment_chat.semantic_search import semantic_search

load_dotenv(".env")
load_dotenv(".secrets")

from utils.clients import get_client

import os
import json

MODEL = os.getenv(
    "MODEL",
    "gpt-4o-mini"
)


client = get_client(
    use_gateway=True
)


instructions = return_instructions()
tools = [search_books, semantic_search, convert_currency]



def call_model(state: MessagesState):

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": instructions
            }
        ]
        +
        [

            {
            "role": (
                "user"
                if msg.type == "human"
                else "assistant"
            ),
            "content": msg.content
            }
            for msg in state["messages"]
        ],
        tools=[
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.args_schema.model_json_schema()
                }
            }
            for tool in tools
        ]
    )

    message = response.choices[0].message
    print("MODEL RESPONSE:")
    print(message)

    print("TOOL CALLS:")
    print(message.tool_calls)
    
    ai_message = AIMessage(
        content=message.content or "",
        tool_calls=[
            {
                "name": tool_call.function.name,
                "args": json.loads(tool_call.function.arguments),
                "id": tool_call.id
            }
            for tool_call in (message.tool_calls or [])
        ]
    )

    return {
        "messages": [ai_message]
    }



def get_graph():

    builder = StateGraph(MessagesState)

    builder.add_node(
        "call_model",
        call_model
    )

    builder.add_node(
        "tools",
        ToolNode(tools)
    )

    builder.add_edge(
        START,
        "call_model"
    )

    builder.add_conditional_edges(
        "call_model",
        tools_condition
    )

    builder.add_edge(
        "tools",
        "call_model"
    )

    return builder.compile()