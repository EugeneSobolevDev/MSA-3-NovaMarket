from locust import HttpUser, task, between
from datetime import datetime
import time

class CircuitBreakerTestUser(HttpUser):
    wait_time = between(0.2, 0.5)
    test_counter = 0
    circuit_breaker_triggered = False

    @task(3)
    def test_circuit_breaker(self):
        self.test_counter += 1
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]

        print(f"Starting Circuit Breaker test...")
        if self.test_counter % 10 < 4:  # 0-3 = fast
            endpoint = "/logistics/fast"
            test_name = "FAST"
        elif self.test_counter % 10 < 7:  # 4-6 = slow
            endpoint = "/logistics/slow"
            test_name = "SLOW"
        else:  # 7-9 = error
            endpoint = "/logistics/error"
            test_name = "ERROR"

        start_time = time.time()

        with self.client.get(endpoint, catch_response=True, name=f"CB-{test_name}") as response:
            response_time = (time.time() - start_time) * 1000
            elapsed_seconds = response_time / 1000

            # Проверяем Circuit Breaker поведение
            if response.status_code == 503 and "Service temporarily unavailable" in response.text:
                print(f"[{timestamp}] !!!CIRCUIT BREAKER ACTIVATED!!!")
                self.circuit_breaker_triggered = True
                response.success()