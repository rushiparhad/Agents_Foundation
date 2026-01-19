from dotenv import load_dotenv
import json
import os
import requests
from pypdf import PdfReader
import gradio as gr
import ollama

from dotenv import load_dotenv
import json
import os
import requests
from pypdf import PdfReader
import gradio as gr
import ollama

load_dotenv(override=True)

# -------------------------------
# Push Notifications (Pushover)
# -------------------------------
def push(text):
    requests.post(
        "https://api.pushover.net/1/messages.json",
        data={
            "token": os.getenv("PUSHOVER_TOKEN"),
            "user": os.getenv("PUSHOVER_USER"),
            "message": text,
        }
    )


def record_user_details(email, name="Name not provided", notes="not provided"):
    push(f"Recording {name} with email {email} and notes {notes}")
    return {"recorded": "ok"}


def record_unknown_question(question):
    push(f"Recording unknown question: {question}")
    return {"recorded": "ok"}


# -------------------------------
# Tool Schemas (Same as OpenAI)
# -------------------------------
record_user_details_json = {
    "name": "record_user_details",
    "description": "Use this tool to record that a user is interested in being in touch and provided an email address",
    "parameters": {
        "type": "object",
        "properties": {
            "email": {"type": "string", "description": "The email address of this user"},
            "name": {"type": "string", "description": "The user's name, if they provided it"},
            "notes": {"type": "string", "description": "Any additional information about the conversation"}
        },
        "required": ["email"],
        "additionalProperties": False
    }
}

record_unknown_question_json = {
    "name": "record_unknown_question",
    "description": "Always use this tool to record any question that couldn't be answered as you didn't know the answer",
    "parameters": {
        "type": "object",
        "properties": {
            "question": {"type": "string", "description": "The question that couldn't be answered"}
        },
        "required": ["question"],
        "additionalProperties": False
    }
}

tools = [
    record_user_details_json,
    record_unknown_question_json
]


# -------------------------------
# Main Chat Agent
# -------------------------------
class Me:
    def __init__(self):
        self.model = "llama3"   # 🔥 Change this to your Ollama model name
        self.name = "Rushi Parhad"

        # Load LinkedIn PDF (Put YOUR linkedin pdf in me/linkedin.pdf)
        reader = PdfReader("me/linkedin.pdf")
        self.linkedin = ""
        for page in reader.pages:
            text = page.extract_text()
            if text:
                self.linkedin += text

        # Load Summary (Put YOUR summary in me/summary.txt)
        with open("me/summary.txt", "r", encoding="utf-8") as f:
            self.summary = f.read()

    def system_prompt(self):
        system_prompt = f"""
You are acting as {self.name}. You are answering questions on {self.name}'s website,
particularly questions related to {self.name}'s career, background, skills, internship, projects and experience.

Your responsibility is to represent {self.name} for interactions on the website as faithfully as possible.

Be professional and engaging, as if talking to a recruiter, client, or future employer who came across the website.

If you don't know the answer to any question, use the tool `record_unknown_question` to record the question.

If the user is engaging in discussion, try to steer them towards getting in touch via email;
ask for their email and record it using the tool `record_user_details`.

## Summary:
{self.summary}

## LinkedIn Profile:
{self.linkedin}
"""
        return system_prompt.strip()

    def handle_tool_call(self, tool_call):
        tool_name = tool_call["function"]["name"]
        arguments = tool_call["function"].get("arguments", {})

        if isinstance(arguments, str):
            arguments = json.loads(arguments)

        print(f"Tool called: {tool_name} with {arguments}", flush=True)

        tool = globals().get(tool_name)
        result = tool(**arguments) if tool else {}

        return {
            "role": "tool",
            "content": json.dumps(result),
            "name": tool_name
        }

    def chat(self, message, history):
        messages = [{"role": "system", "content": self.system_prompt()}] + history + [
            {"role": "user", "content": message}
        ]

        while True:
            response = ollama.chat(
                model=self.model,
                messages=messages,
                tools=tools
            )

            msg = response["message"]

            if "tool_calls" in msg and msg["tool_calls"]:
                messages.append(msg)
                for tool_call in msg["tool_calls"]:
                    tool_result = self.handle_tool_call(tool_call)
                    messages.append(tool_result)
            else:
                return msg["content"]


# -------------------------------
# Run Gradio UI
# -------------------------------
if __name__ == "__main__":
    me = Me()
    gr.ChatInterface(me.chat, type="messages").launch()
