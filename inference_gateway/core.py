"""Small synchronous gateway model for deterministic local tests."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


class GatewayError(RuntimeError):
    pass


class TransientWorkerError(GatewayError):
    pass


class WorkerTimeout(GatewayError):
    pass


@dataclass
class Worker:
    name: str
    capabilities: set[str]
    max_concurrency: int = 2
    healthy: bool = True
    active: int = 0
    scripted_failures: list[str] = field(default_factory=list)

    def invoke(self, payload: dict[str, Any], timeout_ms: int) -> dict[str, Any]:
        if not self.healthy:
            raise TransientWorkerError(f"{self.name} is unhealthy")
        if self.active >= self.max_concurrency:
            raise TransientWorkerError(f"{self.name} concurrency limit reached")
        outcome = self.scripted_failures.pop(0) if self.scripted_failures else "ok"
        if outcome == "timeout":
            raise WorkerTimeout(f"{self.name} exceeded {timeout_ms} ms")
        if outcome == "error":
            raise TransientWorkerError(f"{self.name} synthetic transient error")
        return {"worker": self.name, "accepted": True, "echo": payload, "mode": "mock"}


@dataclass
class CircuitBreaker:
    failure_threshold: int = 2
    cooldown_ticks: int = 3
    failures: int = 0
    open_until: int = 0

    def allow(self, tick: int) -> bool:
        return tick >= self.open_until

    def success(self) -> None:
        self.failures = 0

    def failure(self, tick: int) -> None:
        self.failures += 1
        if self.failures >= self.failure_threshold:
            self.open_until = tick + self.cooldown_ticks


class Gateway:
    def __init__(self, rate_limit_per_window: int = 20) -> None:
        self.workers: dict[str, Worker] = {}
        self.breakers: dict[str, CircuitBreaker] = {}
        self.idempotency: dict[str, dict[str, Any]] = {}
        self.metrics = {"requests": 0, "retries": 0, "failures": 0, "timeouts": 0, "idempotency_hits": 0}
        self.traces: list[dict[str, Any]] = []
        self.tick = 0
        self.rate_limit_per_window = rate_limit_per_window
        self.window_requests = 0

    def register(self, worker: Worker) -> None:
        self.workers[worker.name] = worker
        self.breakers.setdefault(worker.name, CircuitBreaker())
        self.traces.append({"event": "registered", "worker": worker.name, "capabilities": sorted(worker.capabilities)})

    def capabilities(self) -> dict[str, list[str]]:
        mapping: dict[str, list[str]] = {}
        for worker in self.workers.values():
            for capability in worker.capabilities:
                mapping.setdefault(capability, []).append(worker.name)
        return {key: sorted(value) for key, value in sorted(mapping.items())}

    def _candidates(self, capability: str) -> list[Worker]:
        rows = [
            worker
            for worker in self.workers.values()
            if capability in worker.capabilities
            and worker.healthy
            and self.breakers[worker.name].allow(self.tick)
            and worker.active < worker.max_concurrency
        ]
        return sorted(rows, key=lambda worker: (worker.active, worker.name))

    def request(
        self,
        request_id: str,
        capability: str,
        payload: dict[str, Any],
        timeout_ms: int = 250,
        max_retries: int = 2,
    ) -> dict[str, Any]:
        self.tick += 1
        self.metrics["requests"] += 1
        if request_id in self.idempotency:
            self.metrics["idempotency_hits"] += 1
            return {**self.idempotency[request_id], "idempotency_replay": True}
        if self.window_requests >= self.rate_limit_per_window:
            raise GatewayError("synthetic rate window limit exceeded")
        self.window_requests += 1
        attempts = 0
        errors: list[str] = []
        attempted_workers: set[str] = set()
        while attempts <= max_retries:
            candidates = [worker for worker in self._candidates(capability) if worker.name not in attempted_workers]
            if not candidates:
                candidates = self._candidates(capability)
            if not candidates:
                self.metrics["failures"] += 1
                raise GatewayError(f"no healthy worker for capability: {capability}")
            worker = candidates[0]
            attempted_workers.add(worker.name)
            attempts += 1
            worker.active += 1
            self.traces.append({"event": "attempt", "request_id": request_id, "worker": worker.name, "attempt": attempts})
            try:
                result = worker.invoke(payload, timeout_ms)
                self.breakers[worker.name].success()
                result["attempts"] = attempts
                self.idempotency[request_id] = result
                return result
            except WorkerTimeout as error:
                self.metrics["timeouts"] += 1
                errors.append(str(error))
                self.breakers[worker.name].failure(self.tick)
            except TransientWorkerError as error:
                errors.append(str(error))
                self.breakers[worker.name].failure(self.tick)
            finally:
                worker.active -= 1
            if attempts <= max_retries:
                self.metrics["retries"] += 1
        self.metrics["failures"] += 1
        raise GatewayError("request failed after bounded retries: " + " | ".join(errors))

    def health(self) -> dict[str, Any]:
        return {
            "workers": {
                name: {
                    "healthy": worker.healthy,
                    "circuit_open": not self.breakers[name].allow(self.tick),
                    "active": worker.active,
                    "capabilities": sorted(worker.capabilities),
                }
                for name, worker in sorted(self.workers.items())
            },
            "metrics": dict(self.metrics),
        }
