from fastapi import FastAPI
from chatbot.logic import get_response   # ✅ import here

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Welcome to Jusbook AI Chatbot!"}

@app.get("/chat")
def chat(user_query: str):
    response = get_response(user_query)
    return {"response": response}
