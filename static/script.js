document.getElementById("chat-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const input = document.getElementById("user-input");
  const userText = input.value.trim();
  if (!userText) return;
  input.value = "";

  const chatBox = document.getElementById("chat-box");
  chatBox.innerHTML += `<div class="user-msg"><b>You:</b> ${escapeHtml(userText)}</div>`;

  const response = await fetch("/ask", {
    method: "POST",
    body: new URLSearchParams({ question: userText }),
    headers: { "Content-Type": "application/x-www-form-urlencoded" }
  });

  const data = await response.json();
  const answerHtml = linkify(escapeHtml(data.answer));
  chatBox.innerHTML += `<div class="bot-msg">${answerHtml}</div>`;
  chatBox.scrollTop = chatBox.scrollHeight;
});

function escapeHtml(text) {
  if (!text) return "";
  return text.replace(/[&<>"']/g, function (m) {
    return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m];
  });
}

function linkify(text) {
  return text.replace(/(https?:\/\/[^\s]+)/g, function(url) {
    return `<a href="${url}" target="_blank" rel="noopener noreferrer">${url}</a>`;
  }).replace(/\n/g, "<br>");
}
