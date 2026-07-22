from __future__ import annotations

from .core import Gateway, GatewayError, Worker


def build_demo_gateway() -> Gateway:
    gateway = Gateway(rate_limit_per_window=100)
    gateway.register(Worker("mock-llm-a", {"llm"}, scripted_failures=["timeout"]))
    gateway.register(Worker("mock-llm-b", {"llm"}))
    gateway.register(Worker("mock-stt-a", {"stt"}))
    return gateway


def run_demo(requests: int = 6) -> dict:
    gateway = build_demo_gateway()
    results = []
    for index in range(requests):
        capability = "llm" if index % 2 == 0 else "stt"
        results.append(
            gateway.request(
                request_id=f"synthetic-{index:03}",
                capability=capability,
                payload={"synthetic_task": f"request-{index}"},
            )
        )
    return {
        "mode": "deterministic_mock",
        "capabilities": gateway.capabilities(),
        "results": results,
        "health": gateway.health(),
        "trace_events": gateway.traces,
    }
