# Architecture

~~~
client request
     |
idempotency -> rate/concurrency admission -> capability discovery
                                             |
                              health and circuit-breaker aware routing
                                             |
                           mock STT workers / mock LLM workers
                                             |
                      trace hook, metrics snapshot, bounded retry
~~~

The gateway is synchronous and deterministic so failure paths are testable. A production design requires durable idempotency, distributed state, authentication, authorization, secret management, traffic isolation, and observability infrastructure.
