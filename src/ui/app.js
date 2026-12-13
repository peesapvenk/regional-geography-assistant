const questionForm = document.querySelector("#question-form");
const questionInput = document.querySelector("#question");
const answerBox = document.querySelector("#answer");
const askButton = document.querySelector("#ask-button");
const requestStatus = document.querySelector("#request-status");

questionInput.addEventListener("input", () => {
  questionInput.setCustomValidity("");
});

questionForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (askButton.disabled) return;

  const question = questionInput.value.trim();

  if (!question) {
    questionInput.setCustomValidity("Enter a question.");
    questionInput.reportValidity();
    return;
  }

  askButton.disabled = true;
  requestStatus.textContent = "Searching the textbook…";
  answerBox.value = "";

  try {
    const response = await fetch("/api/answer", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    });
    const result = await response.json();
    if (!response.ok) {
      answerBox.value = result.error;
      return;
    }

    answerBox.value = result.answer;
    const citations = result.citations.map((source) =>
      `- ${source.filename}, PDF page ${source.pdf_page}`
    );
    if (citations.length > 0) {
      answerBox.value += `\n\nSources\n${citations.join("\n")}`;
    }
  } catch {
    answerBox.value = "Could not reach the app. Start the Python server and open http://127.0.0.1:8000.";
  } finally {
    askButton.disabled = false;
    requestStatus.textContent = "";
    answerBox.focus();
  }
});
