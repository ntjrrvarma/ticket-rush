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