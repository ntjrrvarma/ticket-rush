# 🎟️ Ticket Rush: The Distributed Locking Experiment

**Can your system handle concurrent ticket bookings without race conditions?**

This project is a **System Design Proof-of-Concept** demonstrating the critical importance of **Distributed Locking** in high-concurrency environments. We simulate concurrent users trying to book the same ticket simultaneously, showing the chaos without locks and the correctness with them.

---

## 🎯 The Problem

In high-concurrency scenarios, multiple processes accessing the same data simultaneously can cause **race conditions**. This project simulates a ticket booking system where 100+ concurrent users all try to book the same seat, revealing the dangers and solutions.

---

## 🔄 The Experiment

We built two API endpoints to test data integrity under concurrent load:

| Mode | Endpoint | Logic | Outcome (100 Concurrent Users) |
|------|----------|-------|---------------------|
| **💀 Risky (Unsafe)** | `POST /book_risky/{seat_id}` | Read seat status → Sleep (simulate lag) → Write booking | **Race Condition:** 100+ "sales" recorded for 1 seat |
| **🛡️ Safe (Protected)** | `POST /book_safe/{seat_id}` | Acquire Redis Lock → Read/Write in critical section → Release Lock | **Data Integrity:** Exactly 1 booking succeeds, rest fail gracefully |

---

## 🛠️ Tech Stack

* **Backend:** [FastAPI](https://fastapi.tiangolo.com/) - High-performance async Python framework
* **Locking & Data Store:** [Redis](https://redis.io/) - In-memory database with atomic operations
* **Load Testing:** [Locust](https://locust.io/) - Simulates concurrent users/traffic
* **Infrastructure:** Docker & Docker Compose - Containerized deployment
* **Frontend:** Vanilla JavaScript (static HTML for booking UI)

---

## 🚀 Quick Start

### Prerequisites
* Docker & Docker Compose (for containerized setup)
* Python 3.9+ (for local development)

### Installation & Running

```bash
# Clone the repository
git clone https://github.com/ntjrrvarma/ticket-rush.git
cd ticket-rush

# Make the run script executable
chmod +x run.sh

# Start Redis and FastAPI server
./run.sh
```

The API will be available at `http://localhost:8080`

---

## 🧪 Running the Experiments

### Experiment 1: The "Risky" Endpoint (Race Condition Demo)

This endpoint has NO locks - watch the corruption happen:

```bash
# 1. Reset the system
curl -X POST http://localhost:8080/reset

# 2. Load test with 100 concurrent users trying to book the same seat
locust -f attack.py --headless -u 100 -r 10 -H http://localhost:8080 --run-time 15s

# 3. Check how many "times" the seat was sold (should be >> 1)
curl http://localhost:8080/get_sold_count/50
```

**Expected Result:** The `sold_count` will be > 1 (e.g., 50+), proving multiple concurrent bookings were recorded for the same seat—data corruption!

---

### Experiment 2: The "Safe" Endpoint (Distributed Lock Demo)

This endpoint uses Redis locks - data stays consistent:

```bash
# 1. Reset the system
curl -X POST http://localhost:8080/reset

# 2. Modify attack.py to target /book_safe/50 instead of /book_risky/50

# 3. Load test with 100 concurrent users
locust -f attack.py --headless -u 100 -r 10 -H http://localhost:8080 --run-time 15s

# 4. Verify data integrity (should be exactly 1)
curl http://localhost:8080/get_sold_count/50
```

**Expected Result:** The `sold_count` will be exactly 1, despite 100+ concurrent booking attempts. Only one request succeeded; others failed gracefully with a "Locked" response.

---

## 🔐 How the Lock Works

The `RedisLock` class in [lock_manager.py](lock_manager.py) implements a simple **SETNX-based distributed lock**:

```python
lock = RedisLock(redis_client, f"seat_{seat_id}")

if not lock.acquire():
    return {"status": "Locked", "msg": "Someone else is booking this seat"}

try:
    # CRITICAL SECTION: Only one user executes this at a time
    if seat_available():
        book_seat()
        return {"status": "Booked"}
finally:
    lock.release()  # Always release, even on error
```

### Key Properties

- **Atomic:** Uses Redis `SET` with `NX` flag (only sets if key doesn't exist)
- **Expiring:** Lock auto-expires after 5 seconds (`px=5000`) to prevent deadlocks
- **Safe Release:** Uses Lua script to verify the lock owner before deletion (prevents accidental release of someone else's lock)

---

## 📂 Project Structure

- **[main.py](main.py)** - FastAPI application with `/book_risky` and `/book_safe` endpoints
- **[lock_manager.py](lock_manager.py)** - Redis distributed lock implementation
- **[attack.py](attack.py)** - Locust load test script (configurable endpoint)
- **[run.sh](run.sh)** - Bash script to start Redis + API server
- **[docker-compose.yml](docker-compose.yml)** - Docker Compose configuration for Redis
- **[requirements.txt](requirements.txt)** - Python dependencies
- **[static/index.html](static/index.html)** - Simple booking UI (optional)

---

## 🎯 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Serves the booking UI |
| `/reset` | POST | Clears all seats and counters |
| `/seats` | GET | Returns list of all 100 seat statuses |
| `/book_risky/{seat_id}` | POST | Book a seat WITHOUT distributed lock (vulnerable to race conditions) |
| `/book_safe/{seat_id}` | POST | Book a seat WITH distributed lock (safe from race conditions) |
| `/get_sold_count/{seat_id}` | GET | Returns how many times a specific seat was "sold" |

---

## 💡 Learning Outcomes

This project demonstrates:

1. **Race Conditions:** How concurrent access without synchronization causes data corruption
2. **Critical Sections:** Why certain operations must be atomic and serialized
3. **Distributed Locking:** How Redis enables synchronization across multiple processes/servers
4. **Lock-Free Alternatives:** When and why you might use Redis locks instead of:
   - Database transactions (doesn't work across microservices)
   - Mutexes (only work within single process)
   - Semaphores (not distributed)

---

## ⚠️ Why Not Just Use Database Transactions?

In **monolithic systems** with a single database, ACID transactions work perfectly. However, in **distributed systems** (microservices architecture):

- Each service may have its own database
- You can't use traditional ACID transactions across services
- **Redis distributed locks** enable cross-service synchronization in real-time

---

## 🚧 Advanced Topics (Potential Extensions)

- **Redlock Algorithm:** Multi-Redis failover-safe locking
- **Optimistic Locking:** Version-based conflict detection
- **Connection Pooling:** Handling thousands of concurrent connections
- **Metrics & Monitoring:** Track lock contention and booking latency

---

## 📊 Sample Results

Running the experiments on a system with 100 concurrent users:

| Metric | Risky Endpoint | Safe Endpoint |
|--------|---|---|
| Total Booking Attempts | 1000+ | 1000+ |
| Successful Bookings | 50-150+ | 1 |
| Data Integrity | ❌ Corrupted | ✅ Preserved |

---

## 🙏 Credits

Built to demonstrate critical distributed systems concepts. Inspired by high-concurrency ticket booking scenarios like "Thalaivar FDFS" movie releases in India.