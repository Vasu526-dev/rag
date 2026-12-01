from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from .config import CHUNK_SIZE, CHUNK_OVERLAP


def load_and_split_pdfs(pdf_paths):

    documents = []

    for pdf_path in pdf_paths:

        loader = PyPDFLoader(str(pdf_path))
        pages = loader.load()

        for page in pages:

            page.metadata["source"] = Path(pdf_path).name
            page.metadata["page"] = (
                int(page.metadata.get("page", 0)) + 1
            )

            documents.append(page)

    if not documents:
        raise ValueError("No readable PDF pages found.")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP
    )

    chunks = splitter.split_documents(documents)

    return [
        chunk for chunk in chunks
        if chunk.page_content.strip()
    ]