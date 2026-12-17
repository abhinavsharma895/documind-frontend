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
- **Search Modes:**
  - Hybrid Search
  - Vector Search
  - Keyword Search
- **Document Filtering:** Search across all saved documents or select a particular document.
- **Chat History:** Create, view, and delete previous conversations.
- **Source Citations:** View supporting document content and references, including PDF page numbers and DOCX paragraph information.
- **Langfuse Integration:** View trace links when provided by the backend.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.12+ | Programming language |
| Streamlit | Frontend framework |
| Requests | HTTP communication with backend |
| Python-dotenv | Environment variable management |
| FastAPI | Backend API integration |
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
| POST | `/chat` | Ask questions about documents |

**Note:** The FastAPI backend must be running and accessible for the frontend to work.

## 🔄 Application Workflow

1. User registers or logs in.
2. Frontend receives a JWT access token.
3. User uploads PDF/DOCX documents or adds a website URL.
4. Frontend sends requests to the FastAPI backend.
5. Backend processes and stores documents.
6. User selects a search mode and asks a question.
7. Backend retrieves relevant content and generates an answer.
8. Frontend displays the answer with source references.
9. Previous documents and conversations can be accessed again after login.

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
