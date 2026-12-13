import json
import logging
from functools import partial
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from src.common.config import PROJECT_ROOT
from src.retrieval.answer import answer_question

UI_FOLDER = PROJECT_ROOT / "src" / "ui"
MAX_QUESTION_LENGTH = 1000
MAX_REQUEST_BYTES = 8192


class AnswerHandler(SimpleHTTPRequestHandler):
    def send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_question(self):
        length = int(self.headers.get("Content-Length", "0"))
        if not 0 < length <= MAX_REQUEST_BYTES:
            raise ValueError("The question request is empty or too large.")

        payload = json.loads(self.rfile.read(length))
        question = payload.get("question") if isinstance(payload, dict) else None
        if not isinstance(question, str) or not question.strip():
            raise ValueError("Enter a question.")
        if len(question) > MAX_QUESTION_LENGTH:
            raise ValueError(f"Keep the question to {MAX_QUESTION_LENGTH} characters or fewer.")
        return question.strip()

    def do_POST(self):
        if self.path != "/api/answer":
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "Unknown endpoint."})
            return
        if self.headers.get_content_type() != "application/json":
            self.send_json(HTTPStatus.UNSUPPORTED_MEDIA_TYPE, {"error": "Send the question as JSON."})
            return

        try:
            question = self.read_question()
        except ValueError as error:
            self.send_json(HTTPStatus.BAD_REQUEST, {"error": str(error)})
            return

        try:
            answer, citations = answer_question(question)
        except SystemExit as error:
            self.send_json(HTTPStatus.SERVICE_UNAVAILABLE, {"error": str(error)})
        except Exception:
            logging.exception("Could not answer the question")
            self.send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": "Something went wrong while answering. Check the Python server."})
        else:
            self.send_json(HTTPStatus.OK, {"answer": answer, "citations": citations})


def main():
    handler = partial(AnswerHandler, directory=UI_FOLDER)
    with ThreadingHTTPServer(("127.0.0.1", 8000), handler) as server:
        print("Open http://127.0.0.1:8000 in your browser.", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
