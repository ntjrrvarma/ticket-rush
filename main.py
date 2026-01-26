from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import redis
import time
from lock_manager import RedisLock  # Ensure lock_manager.py exists!

app = FastAPI()

# Mount the static folder for UI
app.mount("/static", StaticFiles(directory="static"), name="static")

# Connect to Redis
# Note: In docker-compose, hostname is 'redis'. In Codespaces/Local, it might be 'localhost'.
# We use 'localhost' here assuming you run python locally. 
# If running INSIDE Docker, change to 'redis'.
try:
    r = redis.Redis(host='localhost', port=6379, decode_responses=True)
    r.ping() # Check connection
except:
    # Fallback for Docker internal network
    r = redis.Redis(host='redis', port=6379, decode_responses=True)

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
    # Using pipeline for speed
    pipe = r.pipeline()
    for i in range(TOTAL_SEATS):
        pipe.get(f"seat:{i}")
    results = pipe.execute()
    
    # Convert None to "0"
    seats = [int(res or 0) for res in results]
    return seats

# --- 💀 THE BROKEN ENDPOINT (Race Condition) ---
@app.post("/book_risky/{seat_id}")
def book_ticket_risky(seat_id: int):
    key = f"seat:{seat_id}"
    
    # 1. READ (Is it empty?)
    status = r.get(key)
    
    if status == "0":
        # 2. WAIT (Simulate Network Lag - The Trap)
        time.sleep(0.05) 
        
        # 3. WRITE (Book it)
        r.set(key, "1")
        
        # 4. RECORD THE CRIME (Count how many times we sold this seat)
        r.incr(f"sold_count:{seat_id}") 
        
        return {"status": "Booked", "seat": seat_id, "method": "RISKY"}
    
    return {"status": "Failed", "msg": "Already Booked"}

# --- 🤠 THE FIXED ENDPOINT (Distributed Lock) ---
@app.post("/book_safe/{seat_id}")
def book_ticket_safe(seat_id: int):
    # 1. Initialize Lock (Unique per seat)
    lock = RedisLock(r, f"seat_{seat_id}")
    
    # 2. Try to Acquire Lock
    # If locked, return 'Fail' immediately (Fail Fast)
    if not lock.acquire():
        return {"status": "Locked", "msg": "Seat is currently being booked by another user."}
    
    try:
        # --- CRITICAL SECTION STARTS ---
        key = f"seat:{seat_id}"
        status = r.get(key)
        
        if status == "0":
            # Even if we sleep, no one else can enter this block for this seat
            time.sleep(0.05) 
            
            r.set(key, "1")
            
            # Track sales (Should always be 1 now)
            r.incr(f"sold_count:{seat_id}") 
            
            return {"status": "Booked", "seat": seat_id, "method": "SAFE"}
        else:
            return {"status": "Failed", "msg": "Already Booked"}
        # --- CRITICAL SECTION ENDS ---
        
    finally:
        # 3. Always Release Lock
        lock.release()

@app.get("/get_sold_count/{seat_id}")
def get_sales(seat_id: int):
    count = r.get(f"sold_count:{seat_id}") or 0
    return {"seat": seat_id, "tickets_sold": int(count)}