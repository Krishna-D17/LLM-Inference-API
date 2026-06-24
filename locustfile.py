from locust import HttpUser, task, between, LoadTestShape
from requests.adapters import HTTPAdapter


class NoKeepAliveAdapter(HTTPAdapter):
    """Forces Connection: close on every request."""
    def send(self, request, **kwargs):
        request.headers["Connection"] = "close"
        return super().send(request, **kwargs)


class LLMUser(HttpUser):
    wait_time = between(0.5, 1.5)

    def on_start(self):
        # self.client IS the HttpSession — mount adapter directly on it
        self.client.mount("http://", NoKeepAliveAdapter())
        self.client.mount("https://", NoKeepAliveAdapter())
        self.client.keep_alive = False

    @task
    def generate(self):
        self.client.post(
            "/generate",
            json={"prompt": "Explain AI briefly"},
            timeout=120,
            headers={"Connection": "close"}
        )


class SpikeShape(LoadTestShape):
    stages = [
        {"duration": 60,  "users": 2, "spawn_rate": 1},
        {"duration": 120, "users": 4, "spawn_rate": 2},
        {"duration": 180, "users": 6, "spawn_rate": 2},
        {"duration": 240, "users": 3, "spawn_rate": 1},
    ]

    def tick(self):
        run_time = self.get_run_time()
        for stage in self.stages:
            if run_time < stage["duration"]:
                return (stage["users"], stage["spawn_rate"])
        return None