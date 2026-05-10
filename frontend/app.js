const chatBox = document.getElementById("chatBox");
const input = document.getElementById("input");

function addMessage(text, type, meta = "") {

  const div = document.createElement("div");

  div.classList.add("msg", type);

  div.innerHTML = `<div>${text}</div>${meta ? `<div class="meta">${meta}</div>` : ""}`;

  chatBox.appendChild(div);

  chatBox.scrollTop = chatBox.scrollHeight;
}

async function sendMessage() {

  const message = input.value;
  if (!message) return;

  addMessage(message, "user");

  input.value = "";

  addMessage("Thinking...", "ai");

  const res = await fetch("http://localhost:8000/ask", {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({ message })
  });

  const data = await res.json();

  // remove "thinking"
  chatBox.lastChild.remove();

  const response = data.response || {};
  const meta = `Intent: ${response.intent || "unknown"} | Confidence: ${(response.confidence || 0).toFixed(2)}${response.escalated ? " | Escalated" : ""}`;

  addMessage(response.answer || "No response available.", "ai", meta);
}