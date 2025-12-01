from langchain_core.messages import HumanMessage, AIMessage, BaseMessage,SystemMessage
from langgraph.graph import START,END, StateGraph 
from langgraph.graph.message import add_messages
from langchain_openai import ChatOpenAI,OpenAIEmbeddings
from dotenv import load_dotenv
from typing import List,TypedDict,Literal,Annotated,Dict,Any,Optional
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_core.tools import tool
import asyncio

load_dotenv()

llm=ChatOpenAI()

@tool
def calculator(first_num: float, second_num: float, operation: str):
    """Perform the basic arithmetic operation on two numbers.
    Supported operations: add, sub, mul, div"""
    try:
        if operation=="add":
            result = first_num + second_num
        elif operation=="sub":
            result = first_num - second_num
        elif operation=="mul":
            result = first_num * second_num    
        elif operation=="div":
            if second_num == 0:
                return {"error":"Division by zero not allowed"}
            result = first_num / second_num
        else:
            return {"error":f"Unsupported operation '{operation}'"}
        
        return {"first_num":first_num,"second_num":second_num,"operation":operation,"result":result}
    
    except Exception as e:
        return {"error":str(e)}

tools = [calculator]

llm_with_tools = llm.bind_tools(tools)

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

def build_graph():
    async def chat_node(state: ChatState, config=None):
        messages = state["messages"]
        
        response = await llm_with_tools.ainvoke(messages)
        return {"messages": [response]}

    tool_node = ToolNode(tools)

    graph = StateGraph(ChatState)

    #Add nodes
    graph.add_node('chat_node',chat_node)
    graph.add_node("tools", tool_node)

    graph.add_edge(START, "chat_node")
    graph.add_conditional_edges("chat_node", tools_condition)
    graph.add_edge("tools", "chat_node")

    chatbot = graph.compile()

    return chatbot

async def main():
    chatbot  = build_graph()

    result = await chatbot.ainvoke({"messages":[HumanMessage(content="Find the modulous of 132354 and 23 give answer like a cricket commentator.")]})

    print(result['messages'][-1].content)

if __name__ == '__main__':
    asyncio.run(main())




