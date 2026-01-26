# 🎟️ Ticket Rush: The Distributed Locking Experiment

**Can your system handle the "Thalaivar FDFS" traffic spike?**

This project is a **System Design Proof-of-Concept** demonstrating the critical importance of **Distributed Locking** in high-concurrency environments.

We simulate **8,000+ concurrent users** trying to book **1 single ticket** at the exact same second.

---

## 📉 The Experiment

We built two API endpoints to test data integrity under load:

| Mode | Endpoint | Logic | Outcome (100 Users) |
|------|----------|-------|---------------------|
| **💀 Risky** | `/book_risky` | Read DB → Wait → Write DB | **Chaos.** 150+ tickets sold for 1 seat. |
| **🛡️ Safe** | `/book_safe` | **Acquire Redis Lock** → Book → Release | **Order.** Exactly 1 ticket sold. |

---

## 🛠️ Tech Stack

* **Backend:** [FastAPI](https://fastapi.tiangolo.com/) (High-performance Async Python)
* **Database/Locking:** [Redis](https://redis.io/) (In-memory store & Distributed Lock Manager)
* **Load Testing:** [Locust](https://locust.io/) (Swarm simulation)
* **Infrastructure:** Docker & Docker Compose

---

## 🚀 How to Run

### 1. Prerequisites
* Docker & Docker Compose
* Python 3.9+

### 2. Setup
```bash
# Clone the repo
git clone [https://github.com/YOUR_USERNAME/ticket-rush.git](https://github.com/YOUR_USERNAME/ticket-rush.git)
cd ticket-rush

# Start Redis & API
./run.sh

### 3. Run the "Chaos" Test (No Locks)
* Watch the database get corrupted by race conditions.
```bash
# 1. Reset the DB
curl -X POST http://localhost:8080/reset

# 2. Attack with Locust (Headless)
locust -f attack.py --headless -u 100 -r 10 -H http://localhost:8080 --run-time 15s

# 3. Check the damage (Should be > 1)
docker exec $(docker ps -qf "ancestor=redis:alpine") redis-cli get sold_count:50

### 4. Run the "Safe" Test (With Redis Locks)
*Watch the Distributed Lock serialize requests and protect data.

# 1. Modify attack.py to target /book_safe/50
# (Or just switch the endpoint in the script)

# 2. Reset the DB
curl -X POST http://localhost:8080/reset

# 3. Attack Again
locust -f attack.py --headless -u 100 -r 10 -H http://localhost:8080 --run-time 15s

# 4. Verify Integrity (Should be exactly 1)
docker exec $(docker ps -qf "ancestor=redis:alpine") redis-cli get sold_count:50


### 🧠 The Solution: Redis Distributed Lock (Redlock)
We implemented a SETNX (Set if Not Exists) locking mechanism to ensure atomicity.

# The Guard Logic
lock = RedisLock(r, f"seat_{seat_id}")

if not lock.acquire():
    return "Locked! Try again."

try:
    # Critical Section: Only ONE user enters here
    book_ticket()
finally:
    lock.release()

##Why not just a Database Transaction?
*In distributed systems (Microservices), you might not share a single ACID database. Redis Locks allow you to synchronize processes across multiple servers/containers instantly.

📊 Results
Total Requests Sent: 8,396

Time Duration: 15 Seconds

Tickets Available: 1

Actual Tickets Sold: 1

Conclusion: Distributed Locking is non-negotiable for inventory systems.

Built with ☕ and ⚡ by [ntjrrv]