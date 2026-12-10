import {
    CHAT_API_URL
} from "./config.js";

import {
    chatForm,
    chatQuestionInput,
    chatSubmitButton,
    chatMessages,
    clearChatButton
} from "./elements.js";

import {
    chatbotRequestInProgress,
    setChatbotRequestInProgress
} from "./state.js";

import {
    apiRequest
} from "./api.js";


// ---------------------------------------------------
// Submit chatbot question
// ---------------------------------------------------

async function handleChatSubmit(event) {
    event.preventDefault();

    // Prevent multiple requests at the same time.
    if (chatbotRequestInProgress) {
        return;
    }

    const question =
        chatQuestionInput.value.trim();

    if (question.length < 2) {
        addChatMessage(
            "Please enter a valid question.",
            "error"
        );

        chatQuestionInput.focus();

        return;
    }

    // Display the user's question.
    addChatMessage(
        question,
        "user"
    );

    chatQuestionInput.value = "";

    setChatbotRequestInProgress(true);

    setChatLoadingState(true);

    const thinkingMessage =
        addThinkingMessage();

    try {
        const data = await apiRequest(
            CHAT_API_URL,
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    question: question
                })
            }
        );

        thinkingMessage.remove();

        const answer =
            typeof data.answer === "string" &&
            data.answer.trim()
                ? data.answer.trim()
                : "I don't know.";

        addChatMessage(
            answer,
            "bot"
        );
    } catch (error) {
        thinkingMessage.remove();

        addChatMessage(
            error.message,
            "error"
        );
    } finally {
        setChatbotRequestInProgress(false);

        setChatLoadingState(false);

        chatQuestionInput.focus();
    }
}


// ---------------------------------------------------
// Display chatbot message
// ---------------------------------------------------

function addChatMessage(message, type) {
    const messageElement =
        document.createElement("div");

    const messageLabel =
        document.createElement("div");

    const messageContent =
        document.createElement("div");

    messageElement.classList.add(
        "chat-message"
    );

    messageLabel.classList.add(
        "message-label"
    );

    messageContent.classList.add(
        "message-content"
    );

    if (type === "user") {
        messageElement.classList.add(
            "user-message"
        );

        messageLabel.textContent = "You";
    } else if (type === "error") {
        messageElement.classList.add(
            "error-message"
        );

        messageLabel.textContent =
            "Connection Error";
    } else {
        messageElement.classList.add(
            "bot-message"
        );

        messageLabel.textContent =
            "Employee Assistant";
    }

    // textContent prevents script injection.
    messageContent.textContent =
        String(message);

    messageElement.appendChild(
        messageLabel
    );

    messageElement.appendChild(
        messageContent
    );

    chatMessages.appendChild(
        messageElement
    );

    scrollChatToBottom();

    return messageElement;
}


// ---------------------------------------------------
// Chatbot thinking message
// ---------------------------------------------------

function addThinkingMessage() {
    const thinkingMessage =
        document.createElement("div");

    thinkingMessage.className =
        "chat-message bot-message thinking-message";

    const messageLabel =
        document.createElement("div");

    messageLabel.className =
        "message-label";

    messageLabel.textContent =
        "Employee Assistant";

    const messageContent =
        document.createElement("div");

    messageContent.className =
        "message-content";

    messageContent.textContent =
        "Checking employee records...";

    thinkingMessage.appendChild(
        messageLabel
    );

    thinkingMessage.appendChild(
        messageContent
    );

    chatMessages.appendChild(
        thinkingMessage
    );

    scrollChatToBottom();

    return thinkingMessage;
}


// ---------------------------------------------------
// Chatbot loading state
// ---------------------------------------------------

function setChatLoadingState(isLoading) {
    chatSubmitButton.disabled =
        isLoading;

    chatQuestionInput.disabled =
        isLoading;

    chatSubmitButton.textContent =
        isLoading
            ? "Thinking..."
            : "Ask";
}


// ---------------------------------------------------
// Scroll to newest message
// ---------------------------------------------------

function scrollChatToBottom() {
    chatMessages.scrollTop =
        chatMessages.scrollHeight;
}


// ---------------------------------------------------
// Clear chatbot conversation
// ---------------------------------------------------

function clearChatConversation() {
    if (chatbotRequestInProgress) {
        return;
    }

    chatMessages.innerHTML = "";

    addChatMessage(
        "Hello! Ask me a question about the " +
        "employees available in the database.",
        "bot"
    );

    chatQuestionInput.value = "";

    chatQuestionInput.focus();
}


// ---------------------------------------------------
// Set up chatbot event listeners
// ---------------------------------------------------

export function initializeChatbotEvents() {
    chatForm.addEventListener(
        "submit",
        handleChatSubmit
    );

    clearChatButton.addEventListener(
        "click",
        clearChatConversation
    );
}