from locust import HttpUser, task, between

class ThalaivarFan(HttpUser):
    # No waiting. Pure aggression.
    wait_time = between(0, 0)

    @task
    def fight_for_seat_50(self):
        # Everyone wants Seat #50!
        # In a perfect system, only 1 person gets it.
        # In your system? Let's see...
        self.client.post("/book_risky/50")