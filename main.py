import os
import json
import secrets
import threading
import time
import requests
import uvicorn
from datetime import datetime
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

try:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
except NameError:
    BASE_DIR = "/storage/emulated/0"

DOCUMENT_FILE = os.path.join(BASE_DIR, "sop_long.txt")
LOG_FILE = os.path.join(BASE_DIR, "api_log.jsonl")
MODELS = ["gemini-flash-lite-latest", "gemini-2.5-flash", "gemini-3.5-flash"]
LIMIT = int(os.environ.get("RATE_LIMIT", "10"))
WINDOW = int(os.environ.get("RATE_WINDOW", "60"))

app = FastAPI()
recent_calls = []
lock = threading.Lock()


class Question(BaseModel):
    text: str


def get_secret(env_name, filename):
    value = os.environ.get(env_name, "").strip()
    if value:
        return value
    try:
        with open(os.path.join(BASE_DIR, filename), "r") as f:
            return f.read().strip()
    except FileNotFoundError:
        return None


def load_chunks():
    try:
        with open(DOCUMENT_FILE, "r") as f:
            return f.read().split("\n\n")
    except FileNotFoundError:
        return None


def log_call(status, question, source, seconds):
    print("CALL", status, so
