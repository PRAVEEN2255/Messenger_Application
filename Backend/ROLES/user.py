import re
from Backend.REPOSITORY.user_management import *
from typing import Dict
from fastapi import WebSocket

def user_sing_up(name, user_name, password, email, mobile, profile_picture):

    pattern = r"^(?=.*[A-Z])(?=.*[a-z])(?=.*\d)(?=.*[@])[A-Za-z\d@]{8,}$"

    if not re.match(pattern, password):
        return {"message": " Password must be at least 8 characters and contain an uppercase "
                "letter, lowercase letter, number, and @ symbol."}

    if "@" not in email or ".com" not in email:
        return {"message": "Email Invalid"}

    if len(str(mobile)) != 10:
        return {"message": "Mobile Number Invalid"}
    result = data_insert(
        name,
        user_name,
        password,
        email,
        mobile,profile_picture
    )
    return {
        "message": "User Registration Successful",
    }


def user_sing_in(user_name, password):
    found = user_verification(user_name, password)
    if found:
        return {
            "message": "Login Successful",
        }
    return {"message": "Invalid Credentials"}




class ConnectionManager:
    def __init__(self):
        # Maps user_id -> active WebSocket connection
        self.active_connections: Dict[int, WebSocket] = {}

    async def connect(self, user_id: int, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[user_id] = websocket

    def disconnect(self, user_id: int):
        self.active_connections.pop(user_id, None)

    async def send_personal_message(self, receiver_id: int, message: dict):
        websocket = self.active_connections.get(receiver_id)
        if websocket:
            await websocket.send_json(message)


manager = ConnectionManager()
