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
// RAG source display setting
// ---------------------------------------------------

// Set this to true if you want to see which employees
// were retrieved from ChromaDB while testing.
//
// Keep it false for the final application.
const SHOW_RETRIEVED_EMPLOYEES = false;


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

        // Remove the temporary thinking message.
        thinkingMessage.remove();

        const answer =
            typeof data?.answer === "string" &&
            data.answer.trim()
                ? data.answer.trim()
                : "I don't know.";

        addChatMessage(
            answer,
            "bot"
        );

        /*
        The RAG backend may return:

        data.retrieved_employees

        Example:
        [
            {
                emp_id: 101,
                name: "Yash",
                age: 25,
                salary: 85000,
                designation: "SAP ABAP Developer",
                distance: 0.21
            }
        ]
        */

        if (SHOW_RETRIEVED_EMPLOYEES) {
            addRetrievedEmployees(
                data?.retrieved_employees
            );
        }
    } catch (error) {
        // Remove the thinking message only if it
        // is still present in the page.
        if (thinkingMessage.isConnected) {
            thinkingMessage.remove();
        }

        const errorMessage =
            error instanceof Error &&
            error.message
                ? error.message
                : "The chatbot service is unavailable.";

        addChatMessage(
            errorMessage,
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

    // textContent prevents HTML/script injection.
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
// Display employees retrieved by RAG
// ---------------------------------------------------

function addRetrievedEmployees(retrievedEmployees) {
    if (
        !Array.isArray(retrievedEmployees) ||
        retrievedEmployees.length === 0
    ) {
        return;
    }

    const sourceElement =
        document.createElement("div");

    const sourceLabel =
        document.createElement("div");

    const sourceContent =
        document.createElement("div");

    sourceElement.classList.add(
        "chat-message",
        "source-message"
    );

    sourceLabel.classList.add(
        "message-label"
    );

    sourceContent.classList.add(
        "message-content"
    );

    sourceLabel.textContent =
        "Retrieved Records";

    const employeeDescriptions =
        retrievedEmployees.map(
            (employee) => {
                const employeeId =
                    employee?.emp_id ?? "Unknown";

                const employeeName =
                    employee?.name ?? "Unknown";

                const designation =
                    employee?.designation ?? "Unknown";

                let description =
                    `${employeeName} ` +
                    `(ID: ${employeeId}) - ` +
                    `${designation}`;

                if (
                    typeof employee?.distance ===
                    "number"
                ) {
                    description +=
                        ` | Distance: ` +
                        employee.distance.toFixed(4);
                }

                return description;
            }
        );

    sourceContent.textContent =
        employeeDescriptions.join("\n");

    sourceElement.appendChild(
        sourceLabel
    );

    sourceElement.appendChild(
        sourceContent
    );

    chatMessages.appendChild(
        sourceElement
    );

    scrollChatToBottom();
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
        "Searching relevant employee records...";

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

    clearChatButton.disabled =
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
    if (
        !chatForm ||
        !chatQuestionInput ||
        !chatSubmitButton ||
        !chatMessages ||
        !clearChatButton
    ) {
        console.error(
            "One or more chatbot HTML elements " +
            "could not be found."
        );

        return;
    }

    chatForm.addEventListener(
        "submit",
        handleChatSubmit
    );

    clearChatButton.addEventListener(
        "click",
        clearChatConversation
    );
}