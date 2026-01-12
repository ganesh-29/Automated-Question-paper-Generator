 import os
from flask import Flask, request, render_template, jsonify
import requests
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from langchain.text_splitter import CharacterTextSplitter
from langchain_community.vectorstores import FAISS  # Updated import
from langchain_community.document_loaders import TextLoader  # Updated import

# Set up your Groq API key
os.environ["GROQ_API_KEY"] = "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"

app = Flask(__name__)

# Load and preprocess documents
def load_documents(doc_paths):
    documents = []
    for doc_path in doc_paths:
        loader = TextLoader(doc_path)
        documents.extend(loader.load())

    text_splitter = CharacterTextSplitter(chunk_size=10000, chunk_overlap=200)
    chunks = text_splitter.split_documents(documents)

    return chunks

# Create vector store with Groq embeddings
def create_vector_store(docs):
    api_url = 'https://api.groq.com/v1/embed'
    api_key = os.environ["GROQ_API_KEY"]
    embeddings = []

    for doc in docs:
        try:
            response = requests.post(
                api_url,
                headers={'Authorization': f'Bearer {api_key}'},
                json={'text': doc.page_content}
            )
            response.raise_for_status()
            embedding = response.json().get('embedding')
            if not embedding:
                raise ValueError(f"Embedding missing in response: {response.json()}")
            embeddings.append(embedding)
        except Exception as e:
            raise ValueError(f"Error generating embeddings: {e}")

    vector_store = FAISS.from_embeddings(embeddings, docs)
    return vector_store

# Build RAG system
def build_rag_system(vector_store):
    llm_url = 'https://api.groq.com/v1/llm'
    api_key = os.environ["GROQ_API_KEY"]

    def groq_llm(query):
        try:
            response = requests.post(
                llm_url,
                headers={'Authorization': f'Bearer {api_key}'},
                json={'query': query}
            )
            response.raise_for_status()
            return response.json().get('response', "No response received")
        except Exception as e:
            raise ValueError(f"Error querying Groq LLM: {e}")

    retriever = vector_store.as_retriever()

    qa_chain = RetrievalQA(llm=groq_llm, retriever=retriever, return_source_documents=True)
    return qa_chain

# Generate question paper
def generate_question_paper(qa_chain, syllabus, num_questions=10):
    prompt_template = PromptTemplate(
        input_variables=["syllabus", "num_questions"],
        template=(
            "Using the provided syllabus, model papers, and textbooks, create a comprehensive question paper. "
            "The question paper should cover various topics, include {num_questions} questions of varying difficulty levels, "
            "and ensure alignment with the syllabus: {syllabus}."
        )
    )

    query = prompt_template.format(syllabus=syllabus, num_questions=num_questions)
    response = qa_chain({"query": query})

    return response["result"]

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate():
    try:
        syllabus = request.form.get('syllabus')
        num_questions = int(request.form.get('num_questions', 10))

        # Validate inputs
        if not syllabus:
            return jsonify({"error": "Syllabus is required"}), 400

        # Paths to your documents
        doc_paths = [
            r"C:\Users\Admin\Desktop\major\data\model_paper.txt",
            r"C:\Users\Admin\Desktop\major\data\syllabus.txt"
        ]

        # Load and preprocess documents
        documents = load_documents(doc_paths)

        # Create a vector store
        vector_store = create_vector_store(documents)

        # Build RAG system
        question_paper_system = build_rag_system(vector_store)

        # Generate the question paper
        question_paper = generate_question_paper(question_paper_system, syllabus, num_questions)

        return jsonify({"question_paper": question_paper})

    except Exception as e:
        # Log error and return error response
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)
