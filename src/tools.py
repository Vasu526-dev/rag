from langchain.tools import tool
from app.rag import retrieve_documents, format_retrieved_documents

@tool
def search_policy(question: str) -> str:
    """Search all uploaded insurance PDFs for policy coverage, benefits, limits,
    waiting periods, eligibility, conditions, or exclusions."""
    docs = retrieve_documents(question, k=5)
    return format_retrieved_documents(docs)


@tool
def claim_guidance(claim_question: str) -> str:
    """Search uploaded insurance PDFs for claim steps, cashless or reimbursement
    procedures, claim timelines, and required supporting documents."""
    query = (
        "insurance claim process notification procedure required documents "
        "cashless reimbursement " + claim_question
    )
    docs = retrieve_documents(query, k=5)
    return format_retrieved_documents(docs)


@tool
def compare_policies(comparison_question: str) -> str:
    """Search all uploaded PDFs for information to compare insurance products.
    Include the policy/document name and compare only facts found in the sources."""
    docs = retrieve_documents(comparison_question, k=8)
    return format_retrieved_documents(docs)
