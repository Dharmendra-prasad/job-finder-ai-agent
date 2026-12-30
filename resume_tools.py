from langchain_community.document_loaders import PyPDFLoader 
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_core.vectorstores import InMemoryVectorStore 
from langchain_core.tools import create_retriever_tool 

from config import EMBEDDING_MODEL, CHUNK_OVERLAP, CHUNK_SIZE 

# Resume Loading 
def load_resume(file_path: str):
    loader = PyPDFLoader(file_path)
    documents = loader.load()
    return documents


# Reusable function for spliting documents into chunks 
def split_resume(documents, chunk_size = CHUNK_SIZE, chunk_overlap = CHUNK_OVERLAP):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size = chunk_size, 
        chunk_overlap = chunk_overlap
    )
    chunks = text_splitter.split_documents(documents)
    return chunks

# Initialize Vector Store 
def create_vector_store(chunks):

    embeddings = GoogleGenerativeAIEmbeddings ( 
        model=EMBEDDING_MODEL
    )

    vector_store = InMemoryVectorStore.from_documents(
        embedding=embeddings,
        documents=chunks
    )
    return vector_store

# Initialize retriever tool
def create_resume_retriever(vector_store):

    retriever = vector_store.as_retriever(
        search_kwargs={"k": 3}
    )

    return retriever

# Combine everything at one place 
def build_resume_tool(file_path):

    documents = load_resume(file_path)

    chunks = split_resume(documents)

    vector_store = create_vector_store(chunks)

    retriever = create_resume_retriever(vector_store)

    resume_tool = create_retriever_tool(
        retriever,
        name="search_resume",
        description=(
             "Search the user's resume to retrieve information "
                    "about technical skills, professional experience, "
                    "projects, achievements, education and certifications. "
                    "Use this tool when recommending jobs based on the "
                    "user's resume."
                )
        )
    return resume_tool


if __name__ == "__main__":

    resume_tool = build_resume_tool("resume.pdf")

    result = resume_tool.invoke({
        "query": "What are the candidate's technical skills?"
    })

    print(result)