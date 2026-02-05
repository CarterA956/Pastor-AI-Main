import os
import datetime
import re
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_ollama import ChatOllama

# These are the specific 2026 modular imports
from langchain_classic.chains.retrieval import create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate

# 1. SETUP & LOAD DATABASE
print("🧠 Loading the sermon brain...")
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

# Points to the folder created by your ingest script
vector_db = Chroma(
    persist_directory="./sermon_brain_db", 
    embedding_function=embeddings
)

# k=3 means it grabs the 3 most relevant sections of your sermons
retriever = vector_db.as_retriever(search_kwargs={"k": 3})

# Create a folder for the individual responses if it doesn't exist
OUTPUT_DIR = 'ai_responses'
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

# 2. SETUP OLLAMA
# Ensure 'ollama run llama3.2' is running in your other terminal window
llm = ChatOllama(model="llama3.2", temperature=0)

# 3. THE PROMPT (The "Rules" for the AI)
system_prompt = """
You are a helpful assistant for a pastor.

⚠️ RULES:
- You may only answer questions based on the retrieved sermon notes.
- Do NOT use any knowledge from your training data or the internet.
- If the answer is not in the provided notes, reply: "I don't know."
- Always cite the sources retrieved from the sermon documents.

{context}
"""

prompt = ChatPromptTemplate.from_messages([
    ("system", system_prompt),
    ("human", "{input}"),
])

# 4. BUILD THE SEARCH-AND-ANSWER CHAIN
question_answer_chain = create_stuff_documents_chain(llm, prompt)
rag_chain = create_retrieval_chain(retriever, question_answer_chain)

# 5. THE INTERACTIVE LOOP
print(f"\n🙏 Sermon AI Ready! Answers are saved to the '{OUTPUT_DIR}' folder.")
print("Type 'exit' to quit.\n")

while True:
    user_query = input("Question: ")
    
    if user_query.lower() in ['exit', 'quit']:
        print("Goodbye!")
        break
        
    if not user_query.strip():
        continue

    print("🧐 Searching notes and writing response...")
    
    # Run the AI
    result = rag_chain.invoke({"input": user_query})
    answer = result['answer']
    
    # 6. CREATE INDIVIDUAL FILE
    # This cleans the question to make it a valid Windows filename
    clean_name = re.sub(r'[^\w\s-]', '', user_query).strip().replace(" ", "_")[:40]
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    file_path = os.path.join(OUTPUT_DIR, f"{timestamp}_{clean_name}.md")
    
    # Write the content to the new Markdown file
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(f"# Sermon Research Query\n\n")
        f.write(f"**Original Question:** {user_query}\n")
        f.write(f"**Date:** {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write(f"## AI Generated Answer\n{answer}\n\n")
        f.write("---\n### Sources Consulted:\n")
        
        # This lists the filenames of the sermons the AI actually read
        sources = set([doc.metadata.get('source', 'Unknown File') for doc in result['context']])
        for s in sources:
            f.write(f"- {os.path.basename(s)}\n")

    print(f"\n✅ Done! File created: {file_path}")
    print(f"\n{answer}") # Shows ai response
    print("\n" + "="*50 + "\n")