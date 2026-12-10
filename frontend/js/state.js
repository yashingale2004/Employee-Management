// ---------------------------------------------------
// Application state
// ---------------------------------------------------

export let employees = [];

export let editingEmployeeId = null;

export let employeeIdToDelete = null;

export let messageTimer = null;

export let chatbotRequestInProgress = false;


// ---------------------------------------------------
// State update functions
// ---------------------------------------------------

export function setEmployees(employeeData) {
    employees = employeeData;
}

export function setEditingEmployeeId(employeeId) {
    editingEmployeeId = employeeId;
}

export function setEmployeeIdToDelete(employeeId) {
    employeeIdToDelete = employeeId;
}

export function setMessageTimer(timer) {
    messageTimer = timer;
}

export function setChatbotRequestInProgress(value) {
    chatbotRequestInProgress = value;
}