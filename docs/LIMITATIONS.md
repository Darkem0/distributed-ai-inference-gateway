# Limitations

- No network client, distributed consensus, queue, database, identity system, or real tracing backend is included.
- Timeouts are simulated failures, not elapsed-clock cancellation.
- In-memory idempotency is process-local and unsuitable for production.
- The circuit breaker is a compact teaching implementation; it requires load and failure testing before operational use.
- No benchmarks or production availability claims are made.
