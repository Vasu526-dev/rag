const messages = document.getElementById("messages");
const chatForm = document.getElementById("chatForm");
const questionInput = document.getElementById("question");
const sendButton = document.getElementById("sendButton");
const uploadButton = document.getElementById("uploadButton");
const uploadStatus = document.getElementById("uploadStatus");

function addMessage(text, role) {
  const welcome = messages.querySelector(".welcome");
  if (welcome) welcome.remove();

  const node = document.createElement("div");
  node.className = `message ${role}`;
  // textContent prevents model output from being interpreted as HTML.
  node.textContent = text;
  messages.appendChild(node);
  messages.scrollTop = messages.scrollHeight;
}

async function uploadPDF() {
  const file = document.getElementById("pdfFile").files[0];
  if (!file) {
    uploadStatus.textContent = "Choose a PDF file first.";
    return;
  }

  const body = new FormData();
  body.append("file", file);
  uploadButton.disabled = true;
  uploadStatus.textContent = "Uploading PDF and building the vector index. First run may take a few minutes...";

  try {
    const response = await fetch("/upload", { method: "POST", body });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Upload failed.");

    uploadStatus.textContent =
      `${data.message} Indexed ${data.chunks} chunks from ${data.documents.join(", ")}.`;
  } catch (error) {
    uploadStatus.textContent = `Error: ${error.message}`;
  } finally {
    uploadButton.disabled = false;
  }
}

uploadButton.addEventListener("click", uploadPDF);

chatForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const question = questionInput.value.trim();
  if (!question) return;

  addMessage(question, "user");
  questionInput.value = "";
  sendButton.disabled = true;
  addMessage("Thinking and searching your policy documents...", "meta");

  try {
    const response = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question })
    });
    const data = await response.json();

    const status = messages.querySelector(".message.meta");
    if (status) status.remove();

    if (!response.ok) throw new Error(data.detail || "Chat request failed.");

    const answer = typeof data.answer === "string"
      ? data.answer
      : JSON.stringify(data.answer, null, 2);

    addMessage(answer, "assistant");

    if (data.tools_used?.length) {
      addMessage("Tools used: " + [...new Set(data.tools_used.map(x => x.tool))].join(", "), "meta");
    }
  } catch (error) {
    const status = messages.querySelector(".message.meta");
    if (status) status.remove();
    addMessage(`Error: ${error.message}`, "assistant");
  } finally {
    sendButton.disabled = false;
    questionInput.focus();
  }
});

document.querySelectorAll(".suggestion").forEach(button => {
  button.addEventListener("click", () => {
    questionInput.value = button.dataset.question;
    questionInput.focus();
  });
});
