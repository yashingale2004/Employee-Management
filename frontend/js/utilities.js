import {
    messageBox
} from "./elements.js";

import {
    messageTimer,
    setMessageTimer
} from "./state.js";


// ---------------------------------------------------
// Show success or error messages
// ---------------------------------------------------

export function showMessage(message, type) {
    if (messageTimer !== null) {
        clearTimeout(messageTimer);
    }

    messageBox.textContent = message;

    messageBox.className =
        `message ${type}`;

    const timer = setTimeout(() => {
        messageBox.classList.add("hidden");
    }, 4000);

    setMessageTimer(timer);
}


// ---------------------------------------------------
// Format employee salary
// ---------------------------------------------------

export function formatSalary(salary) {
    const numericSalary = Number(salary);

    if (!Number.isFinite(numericSalary)) {
        return "Invalid salary";
    }

    return new Intl.NumberFormat(
        "en-IN",
        {
            style: "currency",
            currency: "INR",
            maximumFractionDigits: 2
        }
    ).format(numericSalary);
}


// ---------------------------------------------------
// Prevent HTML/script injection
// ---------------------------------------------------

export function escapeHtml(value) {
    const element =
        document.createElement("div");

    element.textContent =
        String(value);

    return element.innerHTML;
}