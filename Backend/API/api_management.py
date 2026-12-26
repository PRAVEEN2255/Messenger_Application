from fastapi import FastAPI,Form,File,UploadFile,WebSocketDisconnect,HTTPException
from typing import Optional
from fastapi.responses import Response
from Backend.ROLES.user import *
app = FastAPI()

@app.post("/user/signup")
async def user_signup_api(
    name: str = Form(...),
    user_name: str = Form(...),
    password: str = Form(...),
    email: str = Form(...),
    mobile: str = Form(...),
    profile_photo: Optional[UploadFile] = File(None),
):
    binary_data = await profile_photo.read() if profile_photo else None

    result = user_sing_up(
        name,
        user_name,
        password,
        email,
        mobile,
        binary_data
    )
    return result


@app.post("/user/login")
def user_login_api(username: str = Form(...), password: str = Form(...)):
    user = user_verification(username, password)
    if not user:
        return {"message": "Invalid username or password"}

    return {
        "message": "Login successful!",
        "user": {
            "id": user[0],
            "full_name": user[1],
            "user_name": user[2],
            "email": user[3],
            "phone": user[4],
        },
    }



# 1. Home page: Get all recent chats for a logged-in user
@app.get("/chats/recent/{user_id}")
def get_recent_chats_api(user_id: int):
    chats = get_recent_chats(user_id)
    return {"chats": chats}


# 2. Search users by username (or full name) to start a new chat
@app.get("/users/search")
def search_users_api(query: str, current_user_id: int):
    users = search_users_by_username(query, current_user_id)
    return {"users": users}



# 1. Send a message (text and/or file/image/video)
@app.post("/messages/send")
async def send_message_api(
    sender_id: int = Form(...),
    receiver_id: int = Form(...),
    message_type: str = Form("text"),  # 'text', 'image', 'video', 'file'
    text_content: Optional[str] = Form(None),
    media: Optional[UploadFile] = File(None),
):
    media_data = None
    file_name = None
    mime_type = None

    if media is not None:
        media_data = await media.read()
        file_name = media.filename
        mime_type = media.content_type

    if not text_content and not media_data:
        raise HTTPException(
            status_code=400, detail="Message must contain text or a file."
        )

    message_id = save_message(
        sender_id=sender_id,
        receiver_id=receiver_id,
        message_type=message_type,
        text_content=text_content,
        media_data=media_data,
        file_name=file_name,
        mime_type=mime_type,
    )

    payload = {
        "message_id": message_id,
        "sender_id": sender_id,
        "receiver_id": receiver_id,
        "message_type": message_type,
        "text_content": text_content,
        "file_name": file_name,
        "mime_type": mime_type,
        "media_url": f"/messages/{message_id}/media" if media_data else None,
    }

    # Push instantly to receiver if they are online
    await manager.send_personal_message(receiver_id, payload)

    return {"status": "sent", "data": payload}

# 3. Fetch the binary attachment (image, video, or file)
@app.get("/messages/{message_id}/media")
def get_message_media_api(message_id: int):
    conn = sql.connect("./DATABASE/Messenger.db")
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT media_data, mime_type, file_name FROM Messages WHERE message_id = ?",
            (message_id,),
        )
        row = cursor.fetchone()
    finally:
        conn.close()

    if not row or row[0] is None:
        raise HTTPException(status_code=404, detail="Media not found.")

    media_data, mime_type, file_name = row
    return Response(
        content=media_data,
        media_type=mime_type or "application/octet-stream",
        headers={"Content-Disposition": f'inline; filename="{file_name}"'},
    )


# 3. Get chat history between two users
@app.get("/messages/{user1_id}/{user2_id}")
def get_messages_api(user1_id: int, user2_id: int):
    return {"messages": get_chat_history(user1_id, user2_id)}


# 4. Real-time WebSocket endpoint for each user
@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: int):
    await manager.connect(user_id, websocket)
    try:
        while True:
            # Keep connection alive and optionally handle text sent directly over WS
            data = await websocket.receive_json()
            receiver_id = data.get("receiver_id")
            text_content = data.get("text_content")

            if receiver_id and text_content:
                message_id = save_message(
                    sender_id=user_id,
                    receiver_id=receiver_id,
                    message_type="text",
                    text_content=text_content,
                )
                await manager.send_personal_message(
                    receiver_id,
                    {
                        "message_id": message_id,
                        "sender_id": user_id,
                        "receiver_id": receiver_id,
                        "message_type": "text",
                        "text_content": text_content,
                    },
                )
    except WebSocketDisconnect:
        manager.disconnect(user_id)
