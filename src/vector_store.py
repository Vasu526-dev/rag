from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

from .config import EMBEDDING_MODEL, VECTORSTORE_DIR


def get_embeddings():

    return HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )


def build_faiss_index(chunks):

    embeddings = get_embeddings()

    vector_db = FAISS.from_documents(
        chunks,
        embeddings
    )

    vector_db.save_local(str(VECTORSTORE_DIR))

    return vector_db


def load_faiss_index():

    index_file = VECTORSTORE_DIR / "index.faiss"

    if not index_file.exists():
        raise FileNotFoundError("FAISS index not found.")

    return FAISS.load_local(
        str(VECTORSTORE_DIR),
        get_embeddings(),
        allow_dangerous_deserialization=True
    )


def index_exists():

    return (VECTORSTORE_DIR / "index.faiss").exists()