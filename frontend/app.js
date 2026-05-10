const chatBox = document.getElementById("chatBox");
const input = document.getElementById("input");

function addMessage(text, type) {

  const div = document.createElement("div");

  div.classList.add("msg", type);

  div.innerText = text;

  chatBox.appendChild(div);

  chatBox.scrollTop = chatBox.scrollHeight;
}

async function sendMessage() {

  const message = input.value;
  if (!message) return;

  addMessage(message, "user");

  input.value = "";

  addMessage("Thinking...", "ai");

  const res = await fetch(`http://localhost:8000/chat?q=${encodeURIComponent(message)}`);

  const data = await res.json();

  // remove "thinking"
  chatBox.lastChild.remove();

  addMessage(data.ai, "ai");
}