import {
  loadEmployees,
  initializeEmployeeEvents
} from "./employee.js";


import {
  initializeChatbotEvents
} from "./chatbot.js";


// ---------------------------------------------------
// Floating chatbot elements
// ---------------------------------------------------

let floatingChatButton;
let chatbotPanel;
let closeChatButton;
let chatNotification;
let chatQuestion;
let suggestionButtons;


// ---------------------------------------------------
// Open floating chatbot
// ---------------------------------------------------

function openChatbot() {
  chatbotPanel.classList.add("open");

  floatingChatButton.classList.add("chat-open");

  floatingChatButton.setAttribute(
    "aria-expanded",
    "true"
  );

  // Hide notification after the user opens chatbot
  if (chatNotification) {
    chatNotification.classList.add("hidden");
  }

  // Wait for the opening animation and focus the input
  setTimeout(() => {
    chatQuestion.focus();
  }, 250);
}


// ---------------------------------------------------
// Close floating chatbot
// ---------------------------------------------------

function closeChatbot() {
  chatbotPanel.classList.remove("open");

  floatingChatButton.classList.remove("chat-open");

  floatingChatButton.setAttribute(
    "aria-expanded",
    "false"
  );

  // Return keyboard focus to the floating button
  floatingChatButton.focus();
}


// ---------------------------------------------------
// Toggle floating chatbot
// ---------------------------------------------------

function toggleChatbot() {
  const isChatbotOpen =
    chatbotPanel.classList.contains("open");

  if (isChatbotOpen) {
    closeChatbot();
  } else {
    openChatbot();
  }
}


// ---------------------------------------------------
// Handle suggested questions
// ---------------------------------------------------

function handleSuggestedQuestion(event) {
  const selectedQuestion =
    event.currentTarget.dataset.question;

  if (!selectedQuestion) {
    return;
  }

  chatQuestion.value = selectedQuestion;

  chatQuestion.focus();
}


// ---------------------------------------------------
// Initialize floating chatbot events
// ---------------------------------------------------

function initializeFloatingChatbotEvents() {
  floatingChatButton = document.getElementById(
    "floatingChatButton"
  );

  chatbotPanel = document.getElementById(
    "chatbotPanel"
  );

  closeChatButton = document.getElementById(
    "closeChatButton"
  );

  chatNotification = document.getElementById(
    "chatNotification"
  );

  chatQuestion = document.getElementById(
    "chatQuestion"
  );

  suggestionButtons = document.querySelectorAll(
    ".suggestion-button"
  );


  // Stop initialization if required HTML elements are missing
  if (
    !floatingChatButton ||
    !chatbotPanel ||
    !closeChatButton ||
    !chatQuestion
  ) {
    console.error(
      "Floating chatbot HTML elements were not found."
    );

    return;
  }


  // Open or close chatbot from floating button
  floatingChatButton.addEventListener(
    "click",
    toggleChatbot
  );


  // Close chatbot from X button
  closeChatButton.addEventListener(
    "click",
    closeChatbot
  );


  // Fill the input with a suggested question
  suggestionButtons.forEach((button) => {
    button.addEventListener(
      "click",
      handleSuggestedQuestion
    );
  });


  // Close chatbot when Escape is pressed
  document.addEventListener(
    "keydown",
    (event) => {
      if (
        event.key === "Escape" &&
        chatbotPanel.classList.contains("open")
      ) {
        closeChatbot();
      }
    }
  );
}


// ---------------------------------------------------
// Start application
// ---------------------------------------------------

function initializeApplication() {
  // Initialize employee form, table and CRUD events
  initializeEmployeeEvents();


  // Initialize the existing chatbot logic
  initializeChatbotEvents();


  // Initialize floating chatbot open/close events
  initializeFloatingChatbotEvents();


  // Load employees from the FastAPI backend
  loadEmployees();
}


document.addEventListener(
  "DOMContentLoaded",
  initializeApplication
);