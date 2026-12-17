# 📚 DocuMind – AI Document Chatbot (Frontend)

DocuMind is an AI-powered document chatbot frontend built with **Streamlit**. It allows users to upload documents, add website URLs, and ask questions about their saved content through a conversational interface.

The frontend communicates with a separate **FastAPI backend**, which handles authentication, document processing, storage, retrieval, and AI-generated answers.

## ✨ Features

- **User Authentication:** Register and log in using email and password.
- **JWT Authentication:** Secure API requests using JWT access tokens.
- **Document Upload:** Upload multiple PDF and DOCX files.
- **Website Ingestion:** Add website URLs to save their content.
- **Persistent Document History:** Access previously uploaded documents after logging out and logging back in.
- **AI Chat Interface:** Ask questions about uploaded documents.
- **AI Agent:** Questions go to a LangGraph agent in the backend.
- **Clarifying Questions:** Pick an option or type a reply when the agent needs more detail.
- **Web Search Approval:** Approve or reject a web search before it runs.
- **Route and Tools Display:** See how each answer was produced.
- **Search Modes:**
  - Hybrid Search
  - Vector Search
  - Keyword Search
- **Document Filtering:** Search across all saved documents or select a particular document.
- **Chat History:** Create, view, and delete previous conversations.
- **Source Citations:** View supporting document content and references, including PDF page numbers and DOCX paragraph information.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.12+ | Programming language |
| Streamlit | Frontend framework |
| Requests | HTTP communication with backend |
| Python-dotenv | Environment variable management |
| FastAPI | Backend API integration |
| LangGraph (backend) | Agent workflow |
| JWT | Authentication |

## 📁 Project Structure

```text
documind-frontend/
│
├── app.py              # Main Streamlit application
├── pyproject.toml      # Project dependencies
├── uv.lock             # Dependency lock file
├── .env.example        # Environment configuration template
├── .gitignore          # Git ignore rules
└── README.md            # Project documentation
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/abhinavsharma895/documind-frontend.git
```

### 2. Navigate to the project directory

```bash
cd documind-frontend
```

### 3. Install dependencies

Make sure Python 3.12+ and uv are installed.

```bash
uv sync
```

### 4. Configure environment variables

Create a `.env` file using the example configuration.

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

Update your `.env` file:

```env
DOCUMIND_API_URL=http://127.0.0.1:8000
```

Replace the URL with your deployed FastAPI backend URL when required.

### 5. Run the application

```bash
uv run streamlit run app.py
```

The application will be available at:

```text
http://localhost:8501
```

## 🤖 Using the Agent

**Clarification:** If a question is ambiguous, the agent asks what you mean. Click one of the options or type your answer and press **Send**.

**Web search:** **Allow web search** is on by default. If your question is outside your documents, the app shows the search query with **Approve** and **Reject** buttons. Nothing is searched until you approve. Turn the toggle off to stay within your documents.

**Route and tools:** Each new answer shows a line such as `Route: calculation · Tools: retrieve_documents, calculator`.

| Route | Meaning |
|---|---|
| `simple` | One document lookup |
| `multi` | Comparison or several questions |
| `calculation` | Arithmetic or date differences |
| `summary` | Summary of documents |
| `outside` | Not covered by your documents |
| `small_talk` | Greeting or thanks |

While the agent is waiting for your reply, the chat box is disabled. Starting a new chat or opening another one cancels the waiting question.

## 🔗 Backend Integration

DocuMind frontend communicates with the FastAPI backend using HTTP requests.

The backend is responsible for:

- User registration and authentication.
- Document uploading and processing.
- Document and conversation storage.
- Vector and keyword retrieval.
- AI-powered question answering.
- Returning answers with source references.

The frontend uses the following API endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/auth/register` | Register a user |
| POST | `/auth/login` | Authenticate a user |
| GET | `/auth/me` | Get current user |
| GET | `/documents` | Retrieve saved documents |
| POST | `/documents/upload` | Upload documents |
| POST | `/documents/url` | Save website content |
| DELETE | `/documents/{id}` | Delete a document |
| GET | `/conversations` | Retrieve chat history |
| GET | `/conversations/{id}` | Load a conversation |
| DELETE | `/conversations/{id}` | Delete a conversation |
| POST | `/agent/chat` | Ask the agent a question |
| POST | `/agent/resume` | Send a clarification or web search approval |

**Note:** The FastAPI backend must be running and accessible for the frontend to work.

## 🔄 Application Workflow

1. User registers or logs in.
2. Frontend receives a JWT access token.
3. User uploads PDF/DOCX documents or adds a website URL.
4. Frontend sends requests to the FastAPI backend.
5. Backend processes and stores documents.
6. User selects a search mode and asks a question.
7. The agent picks a path for the question.
8. If needed, it pauses to ask for clarification or web search approval.
9. Frontend displays the answer with its sources, route and tools used.
10. Previous documents and conversations can be accessed again after login.

## 🔐 Environment Variables

| Variable | Description |
|---|---|
| `DOCUMIND_API_URL` | Base URL of the FastAPI backend |

Never commit your actual `.env` file or secret credentials to GitHub.

## 🚀 Future Improvements

- Streaming AI responses.
- Better error handling and loading indicators.
- Improved mobile responsiveness.
- Document preview functionality.
- Enhanced chat interface.


**DocuMind – Making document interaction smarter with AI.**
