Project 1: AI Document Assistant

Overview

AI Document Assistant is a Retrieval-Augmented Generation (RAG) application that allows users to upload PDF documents and ask questions about their contents.

Instead of sending an entire document to GPT, the system retrieves only the most relevant sections using semantic search and provides those sections as context to the language model.

The application also maintains conversation memory, allowing follow-up questions to reference previous interactions.

⸻

Problem Statement

Large documents often contain hundreds of pages of information.

Sending the entire document to GPT is:

* Expensive
* Slow
* Limited by context windows

A better approach is to retrieve only the most relevant information before generating an answer.

This project implements that approach using RAG.

⸻

Features

PDF Upload

Users can upload PDF documents through an API endpoint.

Text Extraction

The system extracts text from uploaded PDFs using PyPDF.

Chunking

Extracted text is split into smaller chunks for efficient retrieval.

Embeddings

Each chunk is converted into a numerical embedding vector using OpenAI’s embedding model.

Vector Database Storage

Chunks and embeddings are stored in ChromaDB.

Semantic Search

User questions are converted into embeddings and compared against stored document embeddings.

The most relevant chunks are retrieved.

GPT Question Answering

Retrieved chunks are sent to GPT-4o-mini as context.

GPT generates answers based only on the retrieved information.

Conversation Memory

The application stores previous user questions and assistant responses.

This enables follow-up questions such as:

“Can you explain that further?”

without repeating the original context.

Source Tracking

Retrieved chunks are returned alongside answers so users can see where the information came from.

Document Summarization

Users can generate summaries of document content using GPT.

⸻

System Architecture

PDF Upload
↓
Text Extraction (PyPDF)
↓
Chunking
↓
OpenAI Embeddings
↓
ChromaDB Storage

Question
↓
Question Embedding
↓
ChromaDB Retrieval
↓
Relevant Chunks
↓
Conversation Memory
↓
GPT-4o-mini
↓
Answer + Sources

⸻

API Endpoints

GET /

Health check endpoint.

Returns application status information.

POST /upload

Uploads a PDF document.

Responsibilities:

* Validate PDF
* Extract text
* Create chunks
* Generate embeddings
* Store in ChromaDB

POST /ask

Accepts:

* document_id
* question

Responsibilities:

* Generate question embedding
* Retrieve relevant chunks
* Load chat history
* Generate answer using GPT
* Save conversation history

Returns:

* Answer
* Sources
* Chat history

POST /summarize

Generates summaries of provided text using GPT.

⸻

Technologies Used

Backend

* Python
* FastAPI

AI

* OpenAI GPT-4o-mini
* OpenAI Embeddings

Vector Database

* ChromaDB

Document Processing

* PyPDF

API Documentation

* Swagger UI
* OpenAPI

Testing

* curl
* FastAPI Docs

⸻

Key Concepts Learned

* REST APIs
* FastAPI
* JSON Requests and Responses
* OpenAI API Integration
* Embeddings
* Vector Databases
* ChromaDB
* Retrieval-Augmented Generation (RAG)
* Semantic Search
* Conversation Memory
* Swagger Documentation
* OpenAPI Specifications
* API Testing with curl

⸻

Outcome

Successfully built a complete AI-powered document question-answering system capable of:

* Processing PDF documents
* Performing semantic search
* Generating context-aware answers
* Maintaining conversation memory
* Returning source references

This project demonstrates practical experience with modern AI application development using Retrieval-Augmented Generation (RAG).