import io
import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from llm_adapter import LLMAdapter, LLMAdapterError


class FakeResponse:
    def __init__(self, data):
        self.data = json.dumps(data).encode()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self.data


class LLMAdapterTests(unittest.TestCase):
    def setUp(self):
        self.adapter = LLMAdapter(
            api_key="test-key",
            model="openrouter/free",
        )

    @patch("llm_adapter.urlopen")
    def test_successful_completion(self, mock_urlopen):
        mock_urlopen.return_value = FakeResponse({
            "choices": [{
                "message": {
                    "role": "assistant",
                    "content": "Привет!"
                }
            }]
        })

        result = self.adapter.complete([
            {"role": "user", "content": "Привет"}
        ])

        self.assertEqual(result, "Привет!")
        request = mock_urlopen.call_args.args[0]
        self.assertEqual(
            request.get_header("Authorization"),
            "Bearer test-key",
        )
        body = json.loads(request.data)
        self.assertEqual(body["model"], "openrouter/free")

    def test_missing_api_key(self):
        adapter = LLMAdapter(api_key="")
        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaises(LLMAdapterError):
                adapter.complete([
                    {"role": "user", "content": "Привет"}
                ])

    def test_empty_messages_rejected(self):
        with self.assertRaises(ValueError):
            self.adapter.complete([])

    def test_invalid_role_rejected(self):
        with self.assertRaises(ValueError):
            self.adapter.complete([
                {"role": "tool", "content": "bad"}
            ])

    @patch("llm_adapter.urlopen")
    def test_http_error(self, mock_urlopen):
        mock_urlopen.side_effect = HTTPError(
            self.adapter.ENDPOINT,
            429,
            "Too Many Requests",
            {},
            io.BytesIO(b'{"error":{"message":"Rate limited"}}'),
        )

        with self.assertRaisesRegex(LLMAdapterError, "HTTP 429"):
            self.adapter.complete([
                {"role": "user", "content": "Привет"}
            ])

    @patch("llm_adapter.urlopen")
    def test_empty_model_response(self, mock_urlopen):
        mock_urlopen.return_value = FakeResponse({"choices": []})

        with self.assertRaises(LLMAdapterError):
            self.adapter.complete([
                {"role": "user", "content": "Привет"}
            ])


if __name__ == "__main__":
    unittest.main()
