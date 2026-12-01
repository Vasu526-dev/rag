# Agentic RAG Insurance Assistant — Groq Edition

A learning project that combines:
- **Groq** (`ChatGroq`) as the LLM provider
- **Streamlit** for the chat interface
- **LangChain** for retrieval-augmented generation
- **FAISS** as a local vector database
- **HuggingFace sentence-transformers** for local embeddings
- **PyPDF** for PDF loading

> The project contains no real insurance data. Use fictional/sample PDFs for learning only.

## 1. Requirements

- Python 3.10 or newer (Python 3.11 is a good choice)
- A Groq API key
- Internet connection for package installation, model downloads, and Groq API calls

Get a Groq API key: https://console.groq.com/keys

## 2. Setup on Windows / VS Code

From the dataset folder shown in the screenshot, change to the project folder:

```powershell
Set-Location .\agentic_rag_groq_project
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Use this project-local `.venv`, not the dataset-level environment one folder above.

If PowerShell blocks activation, run this in the same terminal and activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Install packages:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## 3. Configure Groq

Create a `.env` file in the project folder. The app also reads the existing `src\.env` file:

```powershell
New-Item .env -ItemType File
```

Open `.env` and replace the placeholder:

```env
GROQ_API_KEY=gsk_your_actual_key_here
GROQ_MODEL=llama-3.3-70b-versatile
```

Do not share your key or commit `.env` to GitHub. If the configured model is unavailable on your Groq account, choose a currently supported chat model from the Groq Console and update `GROQ_MODEL`.

## 4. Add documents

Copy your PDF files into `data/`. For example:

```text
data/
  health_policy_dummy.pdf
  life_policy_dummy.pdf
  motor_policy_dummy.pdf
```

You can use your own PDFs or the fictional training PDFs supplied separately.

## 5. Run the app

From the project root, with `.venv` activated:

```powershell
python -m streamlit run src\app.py
```

Streamlit prints the local URL in the terminal. The app saves uploaded PDFs under `data\uploads\` and the FAISS index under `vectorstore\`.

## 6. How the workflow works

1. PDF files are loaded from `data/`.
2. PyPDF extracts page text and metadata.
3. Text is split into overlapping chunks.
4. HuggingFace creates embeddings locally.
5. FAISS indexes the chunks.
6. Groq generates an answer using the retrieved policy evidence.

## 7. Sample questions

- What is the annual sum insured in the health policy?
- What is the waiting period for pre-existing diseases?
- What documents are required for a reimbursement claim?
- Does the life plan include a maturity benefit?
- What is the insured declared value in the motor policy?
- Compare the exclusions in the uploaded policies.

## 8. Important notes and limitations

- First startup may take time because the embedding model downloads to your machine.
- Embeddings are local; Groq is used for LLM generation.
- The starter version indexes all PDFs in one FAISS index. Comparison searches can retrieve mixed-policy chunks. For production, add policy-specific metadata filters, tenant isolation, document access control, and per-customer indexes.
- The starter app is intended for local learning. It does not include authentication, production-grade upload scanning, rate limiting, or persistent chat memory.
- FAISS uses local serialized files. Load only an index created by your own trusted app.
- Scanned/image-only PDFs may need OCR before indexing.
- Never use this demo to approve/deny claims or make real insurance decisions. Always verify information against the actual policy and authorized insurer.
