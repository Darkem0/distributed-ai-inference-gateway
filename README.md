# Distributed AI Inference Gateway

A clean-room, deterministic reference implementation of a service-discovery and routing gateway for generic STT and LLM workers. It is designed for local testing of failure behavior, not as a production control plane.

The default demo uses in-process mock workers and synthetic requests. It includes capability discovery, health-aware selection, bounded retries, timeout budgets, idempotency, a circuit breaker, concurrency limits, metrics, trace hooks, load simulation, and failure injection.

## Quick start

~~~bash
python -m inference_gateway demo
python -m inference_gateway load --requests 24
python -m unittest discover -s tests -v
docker compose up --build
~~~

## Features

- Worker registration and capability discovery.
- Least-active healthy routing, per-worker concurrency limits, and rate-window admission.
- Bounded retry policy with a total timeout budget.
- Idempotency cache for successful request IDs.
- Circuit breaker and health-aware failover.
- Synthetic failure injection for timeout and transient error paths.
- Metric snapshot and trace-event hooks.

## Scope

All workers, request payloads, timings, and failures are generated. The repository contains no internal endpoint, topology, prompt, traffic, customer data, secret, or production-scale claim. See [architecture](docs/ARCHITECTURE.md), [provenance](docs/PROVENANCE.md), and [limitations](docs/LIMITATIONS.md).
