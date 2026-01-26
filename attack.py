from locust import HttpUser, task, between

class ThalaivarFan(HttpUser):
    # No waiting. We want maximum pressure.
    wait_time = between(0, 0)

    @task
    def fight_for_seat_50(self):
        # Target the SAFE endpoint now
        # If distributed locking works, only 1 will succeed!
        self.client.post("/book_safe/50")