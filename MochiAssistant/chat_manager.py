import json
import os
from langchain_core.messages import messages_to_dict,messages_from_dict
from datetime import datetime

def new_chat():
    return f"{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.json",[]

def load_chat_history(file_path):
    if os.path.exists(file_path):
        with open(file_path,'r') as f:
            return messages_from_dict(json.load(f))
    else:
        return new_chat()

def save_chat_history(messages,file_path):
    with open(file_path,'w') as f:
        json.dump(messages_to_dict(messages),f,indent=2)
   