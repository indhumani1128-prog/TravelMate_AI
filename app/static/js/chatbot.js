
function toggleChat() {
    const chat = document.getElementById("chat-window");

    chat.style.display =
        chat.style.display === "flex" ? "none" : "flex";
}

const form = document.getElementById("chat-form");
const input = document.getElementById("chat-input");
const messages = document.getElementById("chat-messages");

function addMessage(text, type) {
    const message = document.createElement("div");
    message.className = type + "-message";
    message.textContent = text;

    messages.appendChild(message);
    messages.scrollTop = messages.scrollHeight;

    return message;
}

form.addEventListener("submit", async function (event) {
    event.preventDefault();

    const question = input.value.trim();

    if (!question) return;

    addMessage(question, "user");
    input.value = "";

    const loading = addMessage("AI is typing...", "bot");

    try {
        const response = await fetch("/chat-api", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ question: question })
        });

        if (!response.ok) {
            throw new Error("Server error");
        }

        const data = await response.json();

        const answer = data.answer || "No answer received.";

        loading.innerHTML = DOMPurify.sanitize(
           marked.parse(answer)
);

    } catch (error) {
        loading.textContent =
            "AI connection error. Please try again.";
    }
});
