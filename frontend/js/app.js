import {
    loadEmployees,
    initializeEmployeeEvents
} from "./employee.js";

import {
    initializeChatbotEvents
} from "./chatbot.js";


// ---------------------------------------------------
// Start application
// ---------------------------------------------------

function initializeApplication() {
    initializeEmployeeEvents();

    initializeChatbotEvents();

    loadEmployees();
}


document.addEventListener(
    "DOMContentLoaded",
    initializeApplication
);