import json
import uuid
import time
import threading
from simple_websocket import ConnectionClosed
from app import sock

clients = {}
timer_running = False
thread_lock = threading.Lock()
current_spin_id = None


def broadcast_all(event, data):
    message = json.dumps({"event": event, "data": data})
    dead = []
    for cid, ws in clients.items():
        try:
            ws.send(message)
        except Exception:
            dead.append(cid)
    for cid in dead:
        clients.pop(cid, None)


def countdown(app):
    global timer_running, current_spin_id

    while timer_running:
        for number in range(0, 11):
            if not timer_running:
                break
            broadcast_all("timer_update", {"timer": number, "mode": "up"})
            time.sleep(1)

        for number in range(10, -1, -1):
            if not timer_running:
                break
            broadcast_all("timer_update", {"timer": number, "mode": "down"})

            if number == 10:
                with app.app_context():
                    broadcast_all("new_spin", {"spin_id": current_spin_id})

            time.sleep(1)


@sock.route("/ws")
def game_ws(ws):
    client_id = str(uuid.uuid4())
    clients[client_id] = ws

    print(f"New client connected: {client_id} | Total online: {len(clients)}")

    try:
        while True:
            raw = ws.receive()
            if raw is None:
                break

            message = json.loads(raw)
            event = message.get("event")
            data = message.get("data", {})

            handle_event(client_id, ws, event, data)

    except ConnectionClosed:
        pass
    finally:
        clients.pop(client_id, None)
        print(f"Client disconnected: {client_id} | Total online: {len(clients)}")


def handle_event(client_id, ws, event, data):
    global timer_running

    if event == "ping":
        ws.send(json.dumps({"event": "pong", "data": {}}))

    elif event == "join_room":
        room = data.get("room", "lobby")
        print(f"Client {client_id} joined room: {room}")
        ws.send(json.dumps({"event": "joined_room", "data": {"room": room}}))

    elif event == "start_timer":
        from flask import current_app
        app = current_app._get_current_object()
        with thread_lock:
            if not timer_running:
                timer_running = True
                t = threading.Thread(target=countdown, args=(app,), daemon=True)
                t.start()
                print("Timer started")
                ws.send(json.dumps({"event": "timer_started", "data": {}}))
            else:
                ws.send(json.dumps({"event": "timer_started", "data": {"note": "already running"}}))

    else:
        ws.send(json.dumps({"event": "error", "data": {"message": f"unknown event '{event}'"}}))