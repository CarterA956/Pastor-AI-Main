import os
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_classic.schema import Document

# 1. SETTINGS
# Ensure this folder exists and contains your .md files
SOURCE_DIR = './converted_markdown' 
DB_DIR = './sermon_brain_db'

print("🚀 Starting the ingestion process...")

# 2. LOAD THE FILES
# We force 'utf-8' to prevent Windows 'charmap' errors
loader = DirectoryLoader(
    SOURCE_DIR, 
    glob="**/*.md", 
    loader_cls=TextLoader,
    loader_kwargs={'encoding': 'utf-8'}
)

print(f"📂 Loading documents from {SOURCE_DIR}...")
docs = loader.load()

# 3. SPLIT BY HEADERS
splitter = RecursiveCharacterTextSplitter(
    chunk_size=1200,
    chunk_overlap=150
)

all_chunks = []

for doc in docs:
    chunks = splitter.split_text(doc.page_content)
    for chunk in chunks:
        all_chunks.append(
            Document(
                page_content=chunk,
                metadata=doc.metadata
            )
        )

print(f"✂️  Split {len(docs)} files into {len(all_chunks)} searchable chunks.")

# 4. INITIALIZE THE FREE EMBEDDING MODEL
# This will download about 22MB of data the first time you run it
print("🧠 Initializing the AI 'Translator' (all-MiniLM-L6-v2)...")
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

# 5. CREATE AND SAVE THE DATABASE
print("💾 Saving the brain to disk...")
vector_db = Chroma.from_documents(
    documents=all_chunks,
    embedding=embeddings,
    persist_directory=DB_DIR
)

print(f"✅ SUCCESS! Your sermon brain is ready in the '{DB_DIR}' folder.")