import unittest
from unittest.mock import patch

import tracing


class TracingTests(unittest.TestCase):
    def test_trace_model_call_uses_explicit_run_id(self):
        class FakeClient:
            def __init__(self):
                self.created_run_id = None
                self.updated_run_id = None

            def create_run(self, **kwargs):
                self.created_run_id = kwargs["run_id"]
                return {"id": kwargs["run_id"]}

            def update_run(self, run_id, **kwargs):
                self.updated_run_id = run_id

            def flush(self):
                pass

        client = FakeClient()

        with patch.object(tracing, "_langsmith", return_value=client):
            response = tracing.trace_model_call(
                lambda: {"ok": True},
                prompt="test prompt",
                model="test-model",
                base_url="http://localhost",
            )

        record = tracing.recent_calls(1)[0]
        self.assertEqual(response, {"ok": True})
        self.assertEqual(record["status"], "success")
        self.assertNotIn("langsmith_error", record)
        self.assertEqual(client.created_run_id, record["id"])
        self.assertEqual(client.updated_run_id, record["id"])

    @patch("tracing.requests.patch")
    @patch("tracing.requests.post")
    def test_http_client_creates_run_with_api_fields(self, post, patch_request):
        post.return_value.status_code = 202
        post.return_value.text = "Run created"
        patch_request.return_value.status_code = 202
        patch_request.return_value.text = "Run updated"

        client = tracing._LangSmithHttpClient(
            "https://api.smith.langchain.com",
            "test-key",
        )
        run_id = "f87afd64-c360-4781-a407-85e8f4189e68"

        client.create_run(
            run_id=run_id,
            name="chat_completion",
            run_type="llm",
            inputs={"messages": [{"role": "user", "content": "hello"}]},
            serialized={"name": "test-model", "type": "freellmapi"},
            project_name="Isabelle",
            extra={"metadata": {"source": "FreeLLMAPI"}},
        )
        client.update_run(run_id, outputs={"response": {"ok": True}})

        payload = post.call_args.kwargs["json"]
        self.assertEqual(payload["id"], run_id)
        self.assertEqual(payload["project_name"], "Isabelle")
        self.assertNotIn("trace_id", payload)
        self.assertNotIn("dotted_order", payload)


if __name__ == "__main__":
    unittest.main()
