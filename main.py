from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import redis
import time

app = FastAPI()

# Mount the static folder for UI
app.mount("/static", StaticFiles(directory="static"), name="static")

# Connect to Redis
r = redis.Redis(host='localhost', port=6379, decode_responses=True)

# Initialize 100 Seats (0-99)
TOTAL_SEATS = 100

@app.get("/")
def read_root():
    return FileResponse('static/index.html')

@app.post("/reset")
def reset_db():
    r.flushall()
    # Create 100 available seats (Key: seat:0, seat:1...)
    # Value: "0" (Available), "1" (Booked)
    for i in range(TOTAL_SEATS):
        r.set(f"seat:{i}", "0")
    return {"msg": "System Reset. 100 Seats Open."}

@app.get("/seats")
def get_seats():
    # Fetch status of all 100 seats
    seats = []
    for i in range(TOTAL_SEATS):
        status = r.get(f"seat:{i}") or "0"
        seats.append(int(status))
    return seats

@app.post("/book_risky/{seat_id}")
def book_ticket_risky(seat_id: int):
    # THE BAD CODE (No Locking)
    # Simulate Race Condition
    
    key = f"seat:{seat_id}"
    status = r.get(key)
    
    if status == "0":
        # Latency Window (Where double booking happens)
        time.sleep(0.05) 
        
        r.set(key, "1")
        return {"status": "Booked", "seat": seat_id}
    
    return {"status": "Failed", "msg": "Already Booked"}