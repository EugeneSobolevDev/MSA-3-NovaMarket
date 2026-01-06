from locust import HttpUser, task, between
from datetime import datetime

class RateLimiterTestUser(HttpUser):
    wait_time = between(0.01, 0.1)

    @task(2)
    def test_web_rate_limit(self):
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]

        with self.client.get("/web-api/", catch_response=True, name="Web-API") as response:
            if response.status_code == 200:
                print(f"[{timestamp}] WEB-API: Success (50 r/s limit)")
            elif response.status_code == 503:
                print(f"[{timestamp}] WEB-API: RATE LIMITED! (50 r/s limit exceeded)")
                response.success()
            else:
                print(f"[{timestamp}] WEB-API: Error {response.status_code}")
                response.failure(f"Status {response.status_code}")

    @task(1)
    def test_mobile_rate_limit(self):
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]

        with self.client.get("/mobile-api/", catch_response=True, name="Mobile-API") as response:
            if response.status_code == 200:
                print(f"[{timestamp}] MOBILE-API: Success (30 r/s limit)")
            elif response.status_code == 503:
                print(f"[{timestamp}] MOBILE-API: RATE LIMITED! (30 r/s limit exceeded)")
                response.success()
            else:
                print(f"[{timestamp}] MOBILE-API: Error {response.status_code}")
                response.failure(f"Status {response.status_code}")