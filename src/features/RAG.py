from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from dotenv import load_dotenv
from langgraph.graph.message import add_messages
from langchain_core.messages import HumanMessage, BaseMessage
from langchain_community.document_loaders import PyPDFLoader
from langgraph.graph import StateGraph, START,END
from typing import Annotated, TypedDict
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.tools import tool
from langchain_community.vectorstores import FAISS
from langgraph.prebuilt import ToolNode, tools_condition

load_dotenv()

llm = ChatOpenAI()

#Load the document
loader = PyPDFLoader()
docs = loader.load()

len(docs)

#Split the document into chunks
splitter = RecursiveCharacterTextSplitter(chunk_size=1000,chunk_overlap=200)
chunks = splitter(docs)

embeddings = OpenAIEmbeddings(model = 'text-embedding-3-small')
vector_store = FAISS.from_documents(chunks,embeddings)

retriever = vector_store.as_retriever(search_type = 'similarity', search_kwargs={'k':4})

@tool
def rag_tool(query):
    """Retieve relevant information from the PDF document.
    Use this tool when the user asks factual or conceptual questions
    that might be answered from the stored documents."""

    result = retriever.invoke(query)

    context = [doc.pagecontent for doc in result] 
    metadata = [doc.metadata for doc in result] 

    return {
        'query':query,
        'context':context,
        'metadata':metadata
    }

tools = [rag_tool]

llm_with_tools = llm.bind_tools(tools)

class ChatState(TypedDict):
    messages : Annotated[list[BaseMessage],add_messages]

def chat_node(state: ChatState):
    messages = state['messages']
    response = llm.invoke(messages)
    return {'messages':[response]}

tool_node = ToolNode(tools)

graph = StateGraph(ChatState)

graph.add_node('chat_node',chat_node)
graph.add_node('tools',tool_node)

graph.add_edge(START, 'chat_node')
graph.add_conditional_edges('chat_node',tools_condition)
graph.add_edge('tools','chat_node')

chatbot = graph.compile()

result = chatbot.invoke({
    'messages':[
        HumanMessage(content = ('Using the pdf notes explain how to find the ideal value of k in KNN'))
    ]
})