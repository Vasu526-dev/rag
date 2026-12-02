from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

DATA_DIR = Path("data")

def load_pdf_documents():
    """Load every PDF from data/ and preserve source filename and page metadata."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    all_pages = []

    for pdf_path in sorted(DATA_DIR.glob("*.pdf")):
        loader = PyPDFLoader(str(pdf_path))
        pages = loader.load()

        for page in pages:
            page.metadata["source"] = pdf_path.name
            # PyPDFLoader page metadata uses a zero-based page number.
            page.metadata["page_number"] = int(page.metadata.get("page", 0)) + 1

        all_pages.extend(pages)

    if not all_pages:
        raise ValueError(
            "No PDF documents found. Put one or more PDF files in the data/ folder."
        )

    return all_pages


def split_documents(pages):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150,
        add_start_index=True,
    )
    chunks = splitter.split_documents(pages)

    # Remove empty chunks that can occur with scanned/image-only PDFs.
    return [chunk for chunk in chunks if chunk.page_content.strip()]
