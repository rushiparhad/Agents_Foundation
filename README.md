# Rushi Portfolio Chatbot (Ollama + Gradio + Tool Calling)

This project is a local AI chatbot built using **Ollama** and **Gradio**, designed to act as a personal portfolio assistant for **Rushi Parhad**.  
It answers questions about Rushi’s background, skills, internship experience, and projects by using information extracted from:

- `me/linkedin.pdf` (LinkedIn profile PDF)
- `me/summary.txt` (custom professional summary)

The chatbot runs completely **offline on local machine** (except optional push notifications).

---

## 🚀 Features

✅ **Local LLM Chatbot using Ollama**  
- Uses an Ollama model like `llama3`, `mistral`, etc.
- No OpenAI API required

✅ **Portfolio-based Q&A**
- Responds like a professional assistant on a personal website
- Focused on career, projects, and skills

✅ **Reads Real Documents**
- Extracts text from LinkedIn PDF using `pypdf`
- Loads a custom summary file for better answers

✅ **Tool Calling + Logging**
The chatbot can call two tools:
1. `record_user_details(email, name, notes)`  
   - Records user email when someone wants to connect

2. `record_unknown_question(question)`  
   - Logs questions the chatbot could not answer

✅ **Optional Pushover Notifications**
- Sends tool-call logs to your phone using Pushover API

✅ **Gradio Web UI**
- Provides a clean browser-based chat interface

---

## 📂 Project Structure

