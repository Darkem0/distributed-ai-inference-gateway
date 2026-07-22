import unittest

from inference_gateway.core import Gateway, GatewayError, Worker


class GatewayTests(unittest.TestCase):
    def test_failover_retries_to_healthy_worker(self):
        gateway = Gateway()
        gateway.register(Worker("a", {"llm"}, scripted_failures=["timeout"]))
        gateway.register(Worker("b", {"llm"}))
        response = gateway.request("one", "llm", {"x": 1})
        self.assertEqual(response["worker"], "b")
        self.assertEqual(response["attempts"], 2)
        self.assertEqual(gateway.metrics["timeouts"], 1)

    def test_idempotency_replays_success(self):
        gateway = Gateway()
        gateway.register(Worker("a", {"stt"}))
        first = gateway.request("same", "stt", {"x": 1})
        second = gateway.request("same", "stt", {"x": 2})
        self.assertEqual(first["echo"], second["echo"])
        self.assertTrue(second["idempotency_replay"])

    def test_no_capability_fails_safely(self):
        gateway = Gateway()
        with self.assertRaises(GatewayError):
            gateway.request("missing", "llm", {})


if __name__ == "__main__":
    unittest.main()
