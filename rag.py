import os
from openai import OpenAI
import faiss
from pypdf import PdfReader
import numpy as np

client = OpenAI()

docs = []
vectors = None
index = None

def load_pdf(path):
    reader = PdfReader(path)
    text = ""
    for page in reader.pages:
        text += page.extract_text()
    return text

def chunk_text(text, size=500):
    return [text[i:i+size] for i in range(0, len(text), size)]

def embed(texts):
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=texts
    )
    return [e.embedding for e in response.data]

def add_document(path):
    global docs, index

    text = load_pdf(path)
    chunks = chunk_text(text)
    embeddings = embed(chunks)

    docs.extend(chunks)

    dim = len(embeddings[0])
    if index is None:
        index = faiss.IndexFlatL2(dim)

    index.add(np.array(embeddings).astype("float32"))

def ask(question):
    q_embed = embed([question])[0]
    D, I = index.search(np.array([q_embed]).astype("float32"), 3)

    context = "\n".join([docs[i] for i in I[0]])

    prompt = f"Answer using the context:\n{context}\nQuestion:{question}"

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role":"user","content":prompt}]
    )

    return response.choices[0].message.content