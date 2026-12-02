from flask import Flask, render_template, jsonify, request
from threading import Semaphore, Lock, Thread
from datetime import datetime
import time

app = Flask(__name__)
CAPACITY = 4
DWELL_SECONDS = 18
parking_gate = Semaphore(CAPACITY)
state_lock = Lock()
slots = [{"slot": i + 1, "vehicle": None, "since": None} for i in range(CAPACITY)]
waiting_order = []
active = {}
events = []
next_vehicle = 1

def log_event(message, kind="info"):
    with state_lock:
        events.insert(0, {"time": datetime.now().strftime("%H:%M:%S"),
                          "message": message, "kind": kind})
        del events[40:]

def snapshot():
    with state_lock:
        occupied = sum(1 for slot in slots if slot["vehicle"])
        return {
            "capacity": CAPACITY,
            "dwell_seconds": DWELL_SECONDS,
            "occupied": occupied,
            "available": CAPACITY - occupied,
            "slots": [dict(slot) for slot in slots],
            "queue": list(waiting_order),
            "active": list(active.values()),
            "events": list(events),
            "semaphore_permits": max(0, CAPACITY - occupied),
            "status": "AVAILABLE" if occupied < CAPACITY else "FULL"
        }

def park_vehicle(vehicle_id):
    acquired = parking_gate.acquire(timeout=120)
    if not acquired:
        with state_lock:
            if vehicle_id in waiting_order:
                waiting_order.remove(vehicle_id)
            active.pop(vehicle_id, None)
        log_event(f"{vehicle_id} timed out while waiting for a parking permit.", "warning")
        return

    with state_lock:
        if vehicle_id in waiting_order:
            waiting_order.remove(vehicle_id)
        free_slot = next((slot for slot in slots if slot["vehicle"] is None), None)
        if free_slot is None:
            # Defensive recovery: never hold a permit without a matching bay.
            parking_gate.release()
            active.pop(vehicle_id, None)
            log_event(f"{vehicle_id} could not be assigned a bay; permit returned.", "warning")
            return
        free_slot["vehicle"] = vehicle_id
        free_slot["since"] = datetime.now().strftime("%H:%M:%S")
        active[vehicle_id] = {"id": vehicle_id, "state": "PARKED", "slot": free_slot["slot"]}
        dwell = DWELL_SECONDS

    log_event(f"{vehicle_id} acquired a permit and entered bay {free_slot['slot']}.", "success")
    time.sleep(dwell)

    with state_lock:
        occupied_slot = next((slot for slot in slots if slot["vehicle"] == vehicle_id), None)
        if occupied_slot:
            occupied_slot["vehicle"] = None
            occupied_slot["since"] = None
        active.pop(vehicle_id, None)

    parking_gate.release()
    log_event(f"{vehicle_id} exited; semaphore permit released.", "info")

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/privacy")
def privacy():
    return render_template("legal.html", page_title="Privacy Policy", page_body=[
        "This academic demonstration runs locally and does not require an account.",
        "The application stores temporary vehicle identifiers and event history in server memory while the process is running.",
        "No analytics, advertising trackers, payment collection or external data sharing are implemented.",
        "Restarting the server clears the in-memory simulation state. Do not enter personal or sensitive information."
    ])

@app.get("/terms")
def terms():
    return render_template("legal.html", page_title="Terms and Conditions", page_body=[
        "This project is an academic demonstration of operating-system synchronization concepts.",
        "It is not a production parking, access-control or road-traffic management system.",
        "Use it only on a trusted local development machine. No uptime, safety or data-retention guarantee is provided.",
        "Validate security, fairness, capacity handling and hardware integration before any real-world deployment."
    ])

@app.get("/api/state")
def api_state():
    return jsonify(snapshot())

@app.post("/api/enter")
def enter():
    global next_vehicle
    with state_lock:
        vehicle_id = f"CAR-{next_vehicle:03d}"
        next_vehicle += 1
        waiting_order.append(vehicle_id)
        active[vehicle_id] = {"id": vehicle_id, "state": "WAITING", "slot": None}
    log_event(f"{vehicle_id} joined the entry queue.", "warning")
    Thread(target=park_vehicle, args=(vehicle_id,), daemon=True).start()
    return jsonify({"vehicle": vehicle_id, "message": "Vehicle added to queue."}), 202

@app.post("/api/config")
def configure():
    global CAPACITY, DWELL_SECONDS, parking_gate, slots
    data = request.get_json(silent=True) or {}
    try:
        capacity = int(data.get("capacity", CAPACITY))
        dwell = int(data.get("dwell_seconds", DWELL_SECONDS))
    except (TypeError, ValueError):
        return jsonify({"error": "Capacity and duration must be whole numbers."}), 400
    if not 1 <= capacity <= 10 or not 3 <= dwell <= 60:
        return jsonify({"error": "Capacity must be 1–10 and duration 3–60 seconds."}), 400
    with state_lock:
        if active or any(slot["vehicle"] for slot in slots):
            return jsonify({"error": "Configuration can change only when all vehicles have exited."}), 409
        CAPACITY = capacity
        DWELL_SECONDS = dwell
        parking_gate = Semaphore(CAPACITY)
        slots = [{"slot": i + 1, "vehicle": None, "since": None} for i in range(CAPACITY)]
    log_event(f"Configuration updated: {CAPACITY} bays, {DWELL_SECONDS}s stay.", "info")
    return jsonify({"message": "Configuration updated.", "state": snapshot()})

@app.post("/api/reset")
def reset():
    with state_lock:
        if active or any(slot["vehicle"] for slot in slots):
            return jsonify({"error": "Wait until every vehicle has exited before resetting."}), 409
        waiting_order.clear()
        events.clear()
    log_event("Simulation reset. All semaphore permits are available.", "info")
    return jsonify({"message": "Simulation reset."})

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False, threaded=True)
