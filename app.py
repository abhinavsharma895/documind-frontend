import os
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="DocuMind",
    page_icon="📚",
    layout="wide",
)

API_URL = os.getenv("DOCUMIND_API_URL", "http://127.0.0.1:8000").rstrip("/")


# -----------------------------------------------------------------------------
# Session state
# -----------------------------------------------------------------------------
DEFAULTS = {
    "token": None,
    "user": None,
    "auth_notice": None,
    "uploader_key": 0,
    "conversation_id": None,
    "messages": [],
}
for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


def api_request(method, path, **kwargs):
    """Call the FastAPI backend, attaching the current user's JWT when available."""
    headers = kwargs.pop("headers", {})
    if st.session_state.token:
        headers["Authorization"] = f"Bearer {st.session_state.token}"

    try:
        return requests.request(
            method,
            f"{API_URL}{path}",
            headers=headers,
            timeout=kwargs.pop("timeout", 120),
            **kwargs,
        )
    except requests.RequestException as error:
        st.error(
            f"Cannot reach the backend at {API_URL}. "
            f"Make sure FastAPI is running. ({error.__class__.__name__})"
        )
        return None


def error_detail(response):
    try:
        detail = response.json().get("detail")
        if isinstance(detail, list):
            return "; ".join(str(item.get("msg", "")) for item in detail)
        return str(detail)
    except (ValueError, AttributeError):
        return response.text or f"Request failed ({response.status_code})."


def show_sources(sources):
    if not sources:
        return
    with st.expander(f"📚 Sources ({len(sources)})"):
        for source in sources:
            st.markdown(f"**[SOURCE {source.get('id')}] {source.get('source', 'Unknown')}**")
            if source.get("file_type") == "pdf":
                st.caption(f"Page: {source.get('page', 'Unknown')}")
            elif source.get("file_type") == "docx":
                st.caption(f"Paragraph: {source.get('paragraph', 'Unknown')}")
            elif source.get("file_type") == "webpage":
                st.caption(f"Webpage: {source.get('title') or source.get('source')}")
            st.write(source.get("text", ""))
def show_sources(sources):
    if not sources:
        return
    with st.expander(f"📚 Sources ({len(sources)})"):
        for source in sources:
            st.markdown(f"**[SOURCE {source.get('id')}] {source.get('source', 'Unknown')}**")
            if source.get("file_type") == "pdf":
                st.caption(f"Page: {source.get('page', 'Unknown')}")
            elif source.get("file_type") == "docx":
                st.caption(f"Paragraph: {source.get('paragraph', 'Unknown')}")
            elif source.get("file_type") == "webpage":
                st.caption(f"Webpage: {source.get('title') or source.get('source')}")
            st.write(source.get("text", ""))

def logout():
    """Clear this browser session only. Documents remain in PostgreSQL."""
    st.session_state.token = None
    st.session_state.user = None
    st.session_state.conversation_id = None
    st.session_state.messages = []
    st.session_state.uploader_key += 1
    st.rerun()


# -----------------------------------------------------------------------------
# Login and registration
# -----------------------------------------------------------------------------
def show_auth():
    st.title("📚 DocuMind")
    st.caption("Log in to chat with your saved documents.")

    if st.session_state.auth_notice:
        st.info(st.session_state.auth_notice)
        st.session_state.auth_notice = None

    login_tab, register_tab = st.tabs(["Login", "Register"])

    with login_tab:
        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login", use_container_width=True)

        if submitted:
            if not email.strip() or not password:
                st.warning("Please enter your email and password.")
            else:
                response = api_request(
                    "POST",
                    "/auth/login",
                    data={"username": email.strip(), "password": password},
                )
                if response is not None:
                    if response.status_code == 200:
                        st.session_state.token = response.json()["access_token"]
                        me = api_request("GET", "/auth/me")
                        if me is not None and me.status_code == 200:
                            st.session_state.user = me.json()
                        elif me is not None:
                            st.session_state.token = None
                            st.error(error_detail(me))
                            st.stop()
                        st.session_state.conversation_id = None
                        st.session_state.messages = []
                        st.session_state.uploader_key += 1
                        st.rerun()
                    else:
                        st.error(error_detail(response))

    with register_tab:
        with st.form("register_form"):
            reg_email = st.text_input("Email", key="register_email")
            reg_password = st.text_input(
                "Password (8 to 64 characters)",
                type="password",
                key="register_password",
            )
            confirm_password = st.text_input(
                "Confirm password",
                type="password",
                key="confirm_register_password",
            )
            register = st.form_submit_button(
                "Create account", use_container_width=True
            )

        if register:
            if not reg_email.strip() or not reg_password:
                st.warning("Please fill all fields.")
            elif reg_password != confirm_password:
                st.error("Passwords do not match.")
            elif not 8 <= len(reg_password) <= 64:
                st.error("Password must be 8 to 64 characters.")
            else:
                response = api_request(
                    "POST",
                    "/auth/register",
                    json={"email": reg_email.strip(), "password": reg_password},
                )
                if response is not None:
                    if response.status_code == 201:
                        st.success("Account created. Please log in.")
                    else:
                        st.error(error_detail(response))


if not st.session_state.token:
    show_auth()
    st.stop()

# Validate the token on every app session and retrieve the current user.
if st.session_state.user is None:
    me_response = api_request("GET", "/auth/me")
    if me_response is None:
        st.stop()
    if me_response.status_code == 200:
        st.session_state.user = me_response.json()
    elif me_response.status_code == 401:
        st.session_state.token = None
        st.session_state.auth_notice = "Your session expired. Please log in again."
        st.rerun()
    else:
        st.error(error_detail(me_response))
        st.stop()


# -----------------------------------------------------------------------------
# Persistent document and conversation API helpers
# -----------------------------------------------------------------------------
def fetch_documents():
    response = api_request("GET", "/documents")
    if response is None:
        return None
    if response.status_code == 200:
        return response.json()
    if response.status_code == 401:
        st.session_state.token = None
        st.session_state.user = None
        st.rerun()
    st.error(f"Could not load document history: {error_detail(response)}")
    return None


def fetch_conversations():
    response = api_request("GET", "/conversations")
    if response is not None and response.status_code == 200:
        return response.json()
    if response is not None and response.status_code != 401:
        st.warning(f"Could not load chat history: {error_detail(response)}")
    return []


def delete_item(path):
    """DELETE a document or conversation. True when it is gone."""
    response = api_request("DELETE", path)
    if response is None:
        return False
    if response.status_code in (204, 404):  # 404 = already deleted
        return True
    st.error(f"Could not delete: {error_detail(response)}")
    return False


def load_conversation(conversation_id):
    response = api_request("GET", f"/conversations/{conversation_id}")
    if response is None:
        return
    if response.status_code == 200:
        data = response.json()
        st.session_state.conversation_id = str(data["id"])
        st.session_state.messages = [
            {"role": message["role"], "content": message["content"]}
            for message in data.get("messages", [])
        ]
        st.rerun()
    else:
        st.error(f"Could not open conversation: {error_detail(response)}")


# This GET is the important persistence fix: documents are reloaded from PostgreSQL
# after every login instead of relying on Streamlit's temporary session state.
documents = fetch_documents()
if documents is None:
    st.stop()

conversations = fetch_conversations()


# -----------------------------------------------------------------------------
# Sidebar
# -----------------------------------------------------------------------------
user_email = (st.session_state.user or {}).get("email", "")
st.sidebar.title("📚 DocuMind")
st.sidebar.caption(f"Logged in: {user_email}")
if st.sidebar.button("Logout", use_container_width=True):
    logout()

st.sidebar.divider()
st.sidebar.subheader("Your document history")

if documents:
    for document in documents:
        file_icon = "🌐" if document.get("file_type") == "webpage" else "📄"
        name = document.get("filename", "Untitled")
        info_column, delete_column = st.sidebar.columns([4, 1])
        info_column.write(f"{file_icon} **{name}**")
        info_column.caption(
            f"{document.get('file_type', '').upper()} · "
            f"{document.get('status', 'unknown').title()} · "
            f"{str(document.get('created_at', ''))[:10]}"
        )
        with delete_column.popover("🗑️"):
            st.write(f"Delete **{name}**? This cannot be undone.")
            if st.button("Delete", key=f"delete_doc_{document['id']}", type="primary"):
                if delete_item(f"/documents/{document['id']}"):
                    st.rerun()
else:
    st.sidebar.info("No saved documents yet. Upload a PDF or DOCX below.")

st.sidebar.divider()
st.sidebar.subheader("Upload new documents")
uploaded_files = st.sidebar.file_uploader(
    "Choose PDF or DOCX files",
    type=["pdf", "docx"],
    accept_multiple_files=True,
    key=f"document_uploader_{st.session_state.uploader_key}",
)

if uploaded_files:
    if st.sidebar.button("Save documents", use_container_width=True):
        succeeded = 0
        duplicates = 0
        errors = []
        progress = st.sidebar.empty()
        for file in uploaded_files:
            progress.write(f"Uploading {file.name}...")
            response = api_request(
                "POST",
                "/documents/upload",
                files={"file": (file.name, file.getvalue(), file.type or "application/octet-stream")},
                timeout=300,
            )
            if response is None:
                errors.append(f"{file.name}: backend unavailable")
            elif response.status_code == 201:
                succeeded += 1
            elif response.status_code == 409:
                duplicates += 1
            else:
                errors.append(f"{file.name}: {error_detail(response)}")
        progress.empty()
        if succeeded:
            st.sidebar.success(f"Saved {succeeded} document(s) permanently.")
        if duplicates:
            st.sidebar.info(f"{duplicates} document(s) were already saved.")
        for problem in errors:
            st.sidebar.error(problem)
        st.session_state.uploader_key += 1
        st.rerun()

st.sidebar.divider()
st.sidebar.subheader("Add a website")
with st.sidebar.form("add_website_form"):
    website_url = st.text_input("Website URL", placeholder="https://example.com")
    add_website = st.form_submit_button("Save website", use_container_width=True)

if add_website:
    if not website_url.strip():
        st.sidebar.warning("Enter a website URL.")
    else:
        with st.spinner("Reading and saving website..."):
            response = api_request(
                "POST", "/documents/url", json={"url": website_url.strip()}, timeout=300
            )
        if response is not None:
            if response.status_code == 201:
                st.success("Website saved successfully.")
                st.rerun()
            elif response.status_code == 409:
                st.info("This website is already saved in your account.")
            else:
                st.error(error_detail(response))

st.sidebar.divider()
st.sidebar.subheader("Search settings")
search_mode = st.sidebar.radio(
    "Search mode", ["hybrid", "vector", "keyword"], index=0
)

# Choose all saved documents or one particular document.
document_options = {"All Documents": None}
for document in documents:
    document_options[f"{document['filename']} · {str(document['id'])[:8]}"] = [document["id"]]
selected_label = st.sidebar.selectbox(
    "Search in",
    list(document_options.keys()),
)
selected_document_ids = document_options[selected_label]

st.sidebar.caption(f"Saved documents: {len(documents)}")

# Saved chat history. Each conversation is fetched from PostgreSQL when selected.
st.sidebar.divider()
st.sidebar.subheader("Chat history")
if st.sidebar.button("＋ New chat", use_container_width=True):
    st.session_state.conversation_id = None
    st.session_state.messages = []
    st.rerun()

for conversation in conversations[:15]:
    conversation_id = str(conversation["id"])
    label = conversation.get("title") or "New conversation"
    open_column, delete_column = st.sidebar.columns([4, 1])
    if open_column.button(label[:38], key=f"open_chat_{conversation_id}", use_container_width=True):
        load_conversation(conversation_id)
    with delete_column.popover("🗑️"):
        st.write("Delete this chat? This cannot be undone.")
        if st.button("Delete", key=f"delete_chat_{conversation_id}", type="primary"):
            if delete_item(f"/conversations/{conversation_id}"):
                if st.session_state.conversation_id == conversation_id:
                    st.session_state.conversation_id = None
                    st.session_state.messages = []
                st.rerun()


# -----------------------------------------------------------------------------
# Chat interface - all retrieval now happens in PostgreSQL via FastAPI /chat.
# -----------------------------------------------------------------------------
st.title("📚 Chat with your documents")
st.caption("Your documents are stored in PostgreSQL and remain available after logout.")

if not documents:
    st.info("Upload a PDF or DOCX, or add a website from the sidebar to get started.")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("latency_ms"):
            st.caption(f"⏱️ {message['latency_ms'] / 1000:.1f} s")
        if message.get("trace_url"):
            st.link_button("View trace in Langfuse", message["trace_url"])
        if message.get("route"):
            tools_text = ", ".join(message.get("tools_used") or []) or "no tools"
            st.caption(f"Route: {message['route']} · Tools: {tools_text}")
        show_sources(message.get("sources"))

def handle_agent_response(response):
    """Show a finished answer, or remember what the agent is waiting for."""
    st.session_state.pending = None
    if response is None:
        return
    if response.status_code != 200:
        st.session_state.messages.append(
            {"role": "assistant", "content": f"Request failed: {error_detail(response)}"})
        return
    result = response.json()
    if result["status"] == "needs_input":
        st.session_state.pending = {
            "run_id": result["run_id"],
            "chat": st.session_state.conversation_id,
            **result["interrupt"],
        }
        return
    st.session_state.conversation_id = result["conversation_id"]
    st.session_state.messages.append({
        "role": "assistant",
        "content": result["answer"],
        "sources": result["sources"],
        "route": result["route"],
        "tools_used": result["tools_used"],
    })


def resume_agent(**reply):
    with st.spinner("Continuing..."):
        response = api_request(
            "POST", "/agent/resume",
            json={"run_id": st.session_state.pending["run_id"], **reply}, timeout=180)
    handle_agent_response(response)
    st.rerun()


pending = st.session_state.get("pending")
# forget the waiting question if the user switched or cleared the chat
if pending and (pending["chat"] != st.session_state.conversation_id
                or not st.session_state.messages):
    pending = st.session_state.pending = None

if pending:
    with st.chat_message("assistant"):
        if pending["type"] == "web_approval":
            st.write("May I search the web with this query?")
            st.code(pending["query"], language=None)
            yes, no = st.columns(2)
            if yes.button("Approve", type="primary"):
                resume_agent(approved=True)
            if no.button("Reject"):
                resume_agent(approved=False)
        else:
            st.write(pending["question"])
            for index, option in enumerate(pending.get("options", [])):
                if st.button(option, key=f"option_{pending['run_id']}_{index}"):
                    resume_agent(answer=option)
            with st.form("clarify_form", clear_on_submit=True):
                typed = st.text_input("Or type your answer")
                if st.form_submit_button("Send") and typed.strip():
                    resume_agent(answer=typed.strip())

allow_web = st.toggle("Allow web search (asks you first)", value=True)
question = st.chat_input("Ask anything about your saved documents...", disabled=bool(pending))

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.spinner("Thinking..."):
        response = api_request("POST", "/agent/chat", json={
            "question": question,
            "conversation_id": st.session_state.conversation_id,
            "document_ids": selected_document_ids,
            "mode": search_mode,
            "allow_web": allow_web,
        }, timeout=180)
    handle_agent_response(response)
    st.rerun()

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Searching your saved documents..."):
            payload = {
                "question": question,
                "conversation_id": st.session_state.conversation_id,
                "document_ids": selected_document_ids,
                "mode": search_mode,
            }
            response = api_request("POST", "/chat", json=payload, timeout=180)

        if response is None:
            answer = "I could not connect to the backend. Please try again."
            sources = []
        elif response.status_code == 200:
            result = response.json()
            answer = result["answer"]
            sources = result.get("sources", [])
            st.session_state.conversation_id = result["conversation_id"]
        else:
            answer = f"Request failed: {error_detail(response)}"
            sources = []

        st.markdown(answer)
        show_sources(sources)

    trace = response.json() if response is not None and response.status_code == 200 else {}
    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer,
            "sources": sources,
            "latency_ms": trace.get("latency_ms"),
            "trace_url": trace.get("trace_url"),
        }
    )
    st.rerun()