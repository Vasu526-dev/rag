from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

from .config import (
    GROQ_API_KEY,
    GROQ_MODEL,
    RETRIEVAL_K
)

from .vector_store import load_faiss_index


SYSTEM_PROMPT = """
You are an intelligent Insurance Policy Assistant.

Answer the question using only the retrieved policy context.

Rules:
1. Never invent insurance coverage.
2. Explain exclusions and waiting periods clearly.
3. If information is missing, say so.
4. Mention the source PDF and page number.
5. Never guarantee claim approval.

Policy Context:
{context}
"""


def answer_question(question, chat_history=None):

    if not GROQ_API_KEY:
        raise ValueError("Groq API key is missing.")

    # Load vector database
    vector_db = load_faiss_index()

    # Retrieve relevant chunks
    docs = vector_db.similarity_search(
        question,
        k=RETRIEVAL_K
    )

    if not docs:
        return "No relevant policy information found.", []

    context = ""

    for doc in docs:

        source = doc.metadata.get("source", "Unknown")
        page = doc.metadata.get("page", "?")

        context += f"""
        Source: {source}
        Page: {page}

        {doc.page_content}

        """

    history = ""

    if chat_history:
        history = "\n".join(
            f"{role}: {message}"
            for role, message in chat_history[-6:]
        )

    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", """
        Previous conversation:
        {history}

        User question:
        {question}
        """)
    ])

    llm = ChatGroq(
        model=GROQ_MODEL,
        api_key=GROQ_API_KEY,
        temperature=0.1
    )

    rag_chain = prompt | llm

    response = rag_chain.invoke({
        "context": context,
        "history": history or "No previous conversation.",
        "question": question
    })

    return response.content, docs