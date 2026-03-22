# AI_ecommerce-analytics
Flask-based analytics engine using Python for date handling and aggregations, LLM (Ollama Mistral) for query understanding, and SQL for data execution.

# AI-Powered E-commerce Analytics using Flask & LLM

This project is an AI-driven natural language analytics system for e-commerce transaction data.
It allows users to ask business questions in plain English (like “last week sales”, “items purchased yesterday”, “amount greater than 500”) and automatically converts them into valid SQLite SQL queries using a local LLM (Ollama – Mistral).

The system executes the generated SQL on an e-commerce database and returns structured results through a Flask web interface, making analytics accessible even to non-technical users.

🚀 Key Features

Natural Language → SQL Conversion
Uses Ollama (Mistral LLM) to generate SQLite SELECT queries from user questions
Smart Date Normalization

# Supports terms like:
yesterday,
last week,
last N weeks,
formats like 12-01-25, Jan 2nd 2025,
Automatic Transaction Type Detection,
Identifies sale or purchase from the question and injects filters automatically
Condition Injection

# Detects conditions like:

item ID (itm123),
quantity greater than N,
amount greater than N,
Query Caching,
Avoids repeated AI calls for the same question using an SQL cache,
Search History Tracking,
Stores recent queries (up to 20) for quick reuse
Secure SQL Execution
Executes only read-only SELECT queries on SQLite

# Tech Stack

Backend: Python, Flask
Database: SQLite
AI Model: Mistral via Ollama (local LLM)
NLP Utilities: dateutil, regex
Frontend: HTML (Jinja2 templates)

# Database Schema

Table: transactions
Column	Description
transaction_id	Unique transaction ID
item_id	Product identifier
customer_name	Customer name
transaction_type	sale / purchase
date	Transaction date
quantity	Quantity
amount	Transaction amount

# Example Queries

“Show sales from last week”,
“Items purchased yesterday”,
“Transactions with amount greater than 1000”,
“itm102 sales in January 2025”,
“Last 2 weeks purchase quantity above 5”.

# Use Case

This project demonstrates how AI can bridge the gap between business users and databases by enabling conversational analytics without requiring SQL knowledge.
It is suitable for:
E-commerce analytics dashboards
AI data assistants
Business intelligence tools
Academic / final-year AI projects

# Future Enhancements

Data visualization (charts & graphs)
Role-based access
Multi-table joins
Export results (CSV / Excel)
Model fine-tuning for SQL accuracy
