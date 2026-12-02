
import hashlib
from pathlib import Path

import streamlit as st

from src.config import (
    DATA_DIR,
    GROQ_API_KEY,
    GROQ_MODEL,
    UPLOAD_DIR
)

from src.ingestion import load_and_split_pdfs

from src.vector_store import (
    build_faiss_index,
    index_exists
)

from src.rag import answer_question


# ----------------------------------
# PAGE CONFIGURATION
# ----------------------------------

st.set_page_config(
    page_title="Insurance Policy Assistant",
    page_icon="🛡️",
    layout="wide"
)


# ----------------------------------
# CUSTOM CSS
# ----------------------------------

st.markdown("""
<style>

.stApp {
    background-color: #f4f7fb;
}

.main-title {
    background: linear-gradient(120deg, #102a43, #176b87);
    padding: 25px;
    border-radius: 15px;
    color: white;
    margin-bottom: 20px;
}

.main-title h1 {
    color: white;
}

.main-title p {
    color: #e0f2fe;
}

[data-testid="stChatMessage"] {
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# ----------------------------------
# HEADER
# ----------------------------------

st.markdown("""
<div class="main-title">

<h1>🛡️ Insurance Policy Assistant</h1>

<p>
Advanced RAG Application using Groq, HuggingFace and FAISS
</p>

</div>
""", unsafe_allow_html=True)


# ----------------------------------
# SESSION STATE
# ----------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []


# ----------------------------------
# SIDEBAR
# ----------------------------------

with st.sidebar:

    st.header("📂 Upload Insurance PDFs")

    st.caption(f"Groq Model: {GROQ_MODEL}")

    if GROQ_API_KEY:
        st.success("Groq API connected")
    else:
        st.error("Groq API key missing")

    uploaded_files = st.file_uploader(
        "Upload your policy PDFs",
        type=["pdf"],
        accept_multiple_files=True
    )

    if st.button(
        "Build FAISS Index",
        type="primary",
        use_container_width=True
    ):

        try:
            with st.spinner("Processing PDFs..."):
                for uploaded in uploaded_files or []:
                    content = uploaded.getvalue()
                    file_hash = hashlib.sha256(content).hexdigest()[:10]
                    filename = Path(uploaded.name).name
                    file_path = UPLOAD_DIR / f"{file_hash}_{filename}"
                    file_path.write_bytes(content)

                pdf_files = (
                    list(DATA_DIR.glob("*.pdf"))
                    + list(UPLOAD_DIR.glob("*.pdf"))
                )

                if not pdf_files:
                    st.warning("Upload PDF files or add them to the data folder.")
                else:
                    chunks = load_and_split_pdfs(
                        pdf_files
                    )

                    build_faiss_index(chunks)

                    st.success(
                        f"FAISS index created! "
                        f"{len(chunks)} chunks indexed."
                    )

        except Exception as error:
            st.error(str(error))

    st.divider()

    st.subheader("Uploaded Documents")

    for pdf in sorted(
        list(DATA_DIR.glob("*.pdf"))
        + list(UPLOAD_DIR.glob("*.pdf"))
    ):
        st.caption(f"📄 {pdf.name}")

    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()


# ----------------------------------
# MAIN CONTENT
# ----------------------------------

chat_column, info_column = st.columns(
    [2, 1]
)


with chat_column:

    st.subheader("💬 Ask your Insurance Question")

    if index_exists():
        st.success("Knowledge base ready")
    else:
        st.info("Upload PDFs and build your FAISS index.")

    # Display conversation history
    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

            if message.get("sources"):

                with st.expander("View Sources"):

                    for source in message["sources"]:

                        st.markdown(
                            f"**{source['name']} — "
                            f"Page {source['page']}**"
                        )

                        st.caption(source["preview"])


    # Chat input
    question = st.chat_input(
        "Ask about coverage, claims, exclusions..."
    )


    if question:

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            if not index_exists():

                answer = "Please build the FAISS index first."
                docs = []

                st.warning(answer)

            else:

                try:

                    with st.spinner(
                        "Searching policies using RAG..."
                    ):

                        history = [
                            (m["role"], m["content"])
                            for m in st.session_state.messages[:-1]
                        ]

                        answer, docs = answer_question(
                            question,
                            history
                        )

                    st.markdown(answer)

                except Exception as error:

                    answer = f"Error: {error}"
                    docs = []

                    st.error(answer)

            # Collect source details
            sources = []
            seen = set()

            for doc in docs:

                name = doc.metadata.get(
                    "source", "Unknown"
                )

                page = doc.metadata.get(
                    "page", "?"
                )

                key = (name, page)

                if key not in seen:

                    seen.add(key)

                    sources.append({
                        "name": name,
                        "page": page,
                        "preview": doc.page_content[:300]
                    })

            if sources:

                with st.expander("Retrieved Policy Sources"):

                    for source in sources:

                        st.markdown(
                            f"**{source['name']} — "
                            f"Page {source['page']}**"
                        )

                        st.caption(source["preview"])

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer,
            "sources": sources
        })


# ----------------------------------
# RIGHT SIDE INFORMATION
# ----------------------------------

with info_column:

    st.subheader("⚙️ RAG Architecture")

    st.markdown("""
    **1. Document Loading**

    Read uploaded insurance PDFs.

    **2. Text Splitting**

    Divide text into chunks.

    **3. Embeddings**

    Convert text into vectors.

    **4. FAISS**

    Store and retrieve vectors.

    **5. Groq LLM**

    Generate answers using retrieved context.

    **6. Sources**

    Display PDF name and page number.
    """)

    st.divider()

    st.subheader("💡 Example Questions")

    st.markdown("""
    - What are the policy exclusions?
    - Explain the waiting period.
    - What documents are needed for claims?
    - What is the coverage limit?
    - Does the policy cover hospitalization?
    """)
