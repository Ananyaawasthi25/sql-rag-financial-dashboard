from langchain_community.document_loaders import TextLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI

def get_text(resp) -> str:
    c = getattr(resp, "content", resp)
    if isinstance(c, list):
        return "".join(p.get("text", "") if isinstance(p, dict) else str(p) for p in c).strip()
    return str(c).strip()

def query_financial_rag(user_question: str, doc_path: str = "data/q3_financial_notes.txt"):
    if doc_path.lower().endswith(".pdf"):
        loader = PyPDFLoader(doc_path)
    else:
        loader = TextLoader(doc_path, encoding="utf-8")

    docs = loader.load()

    splitter = RecursiveCharacterTextSplitter(chunk_size=600, chunk_overlap=100)
    chunks = splitter.split_documents(docs)

    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
    vectorstore = Chroma.from_documents(chunks, embeddings)

    retrieved_docs = vectorstore.similarity_search(user_question, k=3)
    context = "\n\n".join([doc.page_content for doc in retrieved_docs])

    llm = ChatGoogleGenerativeAI(model="gemini-3-flash-preview", temperature=0)
    prompt = f"""
    Answer the financial question using ONLY the provided document context. 
    Cite specific numbers, sections, or policies from the text.

    Context:
    {context}

    Question: {user_question}
    """

    response = get_text(llm.invoke(prompt))
    return response, context
