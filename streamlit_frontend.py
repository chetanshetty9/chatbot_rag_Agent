import uuid

import streamlit as st
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from src.features.langgraph_backend import (
    chatbot,
    generate_title_from_message,
    ingest_pdf,
    retrieve_all_threads,
)


# ***** Utility functions ********
def generate_thread_id():
    thread_id = uuid.uuid4()
    return thread_id

def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)
        st.session_state['chat_thread_names'][thread_id] = "Untitled Chat"

def reset_chat():
    # Create a new ID
    thread_id = generate_thread_id()
    # Assign the thread_ID to state
    st.session_state['thread_id']=thread_id
    add_thread(st.session_state['thread_id'])
    # Clear the message history
    st.session_state['message_history']=[]

def load_conversation(thread_id):
    return chatbot.get_state(config={'configurable':{'thread_id':thread_id}}).values['messages']

# **** Session setup*****
if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id']=generate_thread_id()

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = retrieve_all_threads()

if 'chat_thread_names' not in st.session_state:
    st.session_state['chat_thread_names'] = {}  # {thread_id: "Untitled Chat"}

add_thread(st.session_state['thread_id'])


# **** Sidebar UI ****
st.sidebar.title('Langgraph chatbot')

if st.sidebar.button('New Chat'):
    reset_chat()

# --- PDF Upload Section ---
st.sidebar.subheader("Upload a PDF for this chat")
uploaded_file = st.sidebar.file_uploader(
    "Drag and drop file here or browse",
    type="pdf",
    key=f"pdf_uploader_{st.session_state['thread_id']}"
)

if uploaded_file:
    # Store uploaded file in session state
    if 'chat_pdfs' not in st.session_state:
        st.session_state['chat_pdfs'] = {}
    st.session_state['chat_pdfs'][st.session_state['thread_id']] = uploaded_file

    # --- Ingest PDF immediately to create a retriever ---
    try:
        # Read the bytes and ingest
        pdf_bytes = uploaded_file.read()
        ingest_pdf(pdf_bytes, st.session_state['thread_id'], uploaded_file.name)
        st.sidebar.success(f"Uploaded & indexed: {uploaded_file.name}")
    except Exception as e:
        st.sidebar.error(f"Failed to index PDF: {e}")
else:
    st.sidebar.info("No PDF indexed yet.")

st.sidebar.header('My conversations')

for thread_id in st.session_state['chat_threads'][::-1]:
    name = st.session_state['chat_thread_names'].get(thread_id, str(thread_id))

    # if st.sidebar.button(str(thread_id)) :
    if st.sidebar.button(name):
        st.session_state['thread_id'] = thread_id
        messages = load_conversation(thread_id)

        temp_messages=[]
        for msg in messages:
            if isinstance(msg, HumanMessage):
                role='user'
            else:
                role='assistant'
            temp_messages.append({'role':role,'content':msg.content})
        st.session_state['message_history'] = temp_messages

# **** Loading conversation history ****
for msg in st.session_state['message_history']:
    with st.chat_message(msg['role']):
        st.text(msg['content'])

user_input = st.chat_input("Type here")

thread_id = st.session_state['thread_id']



if user_input:
    # ---- INSERT TITLE GENERATION HERE ---
    # -
    # Only generate a title if it's still using the default
    if st.session_state['chat_thread_names'][thread_id] == "Untitled Chat":
        title = generate_title_from_message(user_input, thread_id)
        # Remove surrounding quotes if present
        title = title.strip('"').strip("'")  
        st.session_state['chat_thread_names'][thread_id] = title

    # **** First add the message to message_history ****
    st.session_state['message_history'].append({'role':'user','content':user_input})
    with st.chat_message('user'):
        st.text(user_input)
    
    CONFIG = {"configurable":{"thread_id":st.session_state['thread_id']}}

    # **** First add the message to message history ****
    with st.chat_message('assistant'):
        
        status_holder = {"box": None}

        def ai_only_stream():
            for message_chunk, metadata in chatbot.stream(
                {'messages':[HumanMessage(content=user_input)]},
                config=CONFIG,
                stream_mode="messages"
            ):
                if isinstance(message_chunk, ToolMessage):
                    tool_name = getattr(message_chunk, "name", "tool")
                    if status_holder["box"] is None:
                        status_holder["box"] = st.status(
                            f"🔧 Using `{tool_name}` …", expanded=True
                        )
                    else:
                        status_holder["box"].update(
                            label=f"🔧 Using `{tool_name}` …",
                            state="running",
                            expanded=True,
                        )
                if isinstance(message_chunk, AIMessage):
                    yield message_chunk.content
        
        ai_message = st.write_stream(ai_only_stream())

        # Finalize only if a tool was actually used
        if status_holder["box"] is not None:
            status_holder["box"].update(
                label="✅ Tool finished", state="complete", expanded=False
            )

    # **** Save in session_state ****
    st.session_state['message_history'].append({'role':'assistant','content':ai_message})



#==================================================================================================== 

    #     full_response = ""
    #     message_placeholder = st.empty()  # placeholder to update response live

    # # Stream generator
    # for message_chunk, metadata in chatbot.stream(
    #     {'messages':[HumanMessage(content=user_input)]},
    #     config=CONFIG,
    #     stream_mode="messages"
    # ):
    #     full_response += message_chunk.content
    #     message_placeholder.text(full_response)  # update live

    # Save in session_state
    # st.session_state['message_history'].append({'role':'assistant','content':full_response})
