import unittest
from unittest.mock import patch

from rag import NO_ANSWER, load_knowledge, respond


class TelecomAssistantTests(unittest.TestCase):
    def setUp(self):
        self.documents = load_knowledge()

    def test_persian_digit_variants(self):
        for digits in ("۱۰", "١٠", "10"):
            with self.subTest(digits=digits):
                answer, sources, mode = respond(f"بسته ماهانه {digits} گيگ چنده؟", self.documents)
                self.assertIn("۸۹٬۰۰۰", answer)
                self.assertEqual(["P03"], [item["id"] for item in sources])
                self.assertEqual("local", mode)

    def test_service_question(self):
        _, sources, _ = respond("چقدر اینترنت مونده؟", self.documents)
        self.assertEqual("S01", sources[0]["id"])

    def test_comparison(self):
        _, sources, _ = respond("بسته هفتگی و بسته ماهانه", self.documents)
        self.assertEqual({"P02", "P03"}, {item["id"] for item in sources})

    def test_unsupported(self):
        for question in ("آب‌وهوا چطوره؟", "تعرفه تماس رومینگ", "بسته ۲۰۰ گیگ"):
            with self.subTest(question=question):
                self.assertEqual((NO_ANSWER, [], "unmatched"), respond(question, self.documents))

    @patch("rag.urlopen", side_effect=TimeoutError)
    def test_model_timeout_falls_back(self, _):
        answer, sources, mode = self.with_model()
        self.assertIn("۸۹٬۰۰۰", answer)
        self.assertEqual("P03", sources[0]["id"])
        self.assertEqual("fallback", mode)

    @patch("rag.json.load", return_value={"choices": [{"message": {
        "content": '{"answer":"۸۹٬۰۰۰ تومان","citations":["P03"]}'
    }}]})
    @patch("rag.urlopen")
    def test_model_response(self, _, __):
        answer, sources, mode = self.with_model()
        self.assertEqual("۸۹٬۰۰۰ تومان", answer)
        self.assertEqual("P03", sources[0]["id"])
        self.assertEqual("llm", mode)

    @patch("rag.json.load", return_value={"choices": [{"message": {
        "content": '{"answer":"قیمت فرضی","citations":["P99"]}'
    }}]})
    @patch("rag.urlopen")
    def test_invalid_citation_falls_back(self, _, __):
        self.assertEqual("fallback", self.with_model()[2])

    def with_model(self):
        return respond("بسته ماهانه", self.documents, key="mock", model="mock",
                       base_url="https://example.invalid/v1")


if __name__ == "__main__":
    unittest.main()
