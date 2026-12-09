// Because FastAPI serves the frontend and API from the same server,
// we only need a relative API URL.
const API_URL = "/api/employees";


// ---------------------------------------------------
// HTML element references
// ---------------------------------------------------

const employeeForm = document.getElementById("employeeForm");
const empIdInput = document.getElementById("empId");
const nameInput = document.getElementById("name");
const ageInput = document.getElementById("age");
const salaryInput = document.getElementById("salary");
const designationInput = document.getElementById("designation");

const formTitle = document.getElementById("formTitle");
const submitButton = document.getElementById("submitButton");
const cancelButton = document.getElementById("cancelButton");
const refreshButton = document.getElementById("refreshButton");

const employeeTableBody = document.getElementById("employeeTableBody");
const employeeCount = document.getElementById("employeeCount");
const emptyState = document.getElementById("emptyState");
const searchInput = document.getElementById("searchInput");
const messageBox = document.getElementById("messageBox");

const deleteModal = document.getElementById("deleteModal");
const deleteEmployeeId = document.getElementById("deleteEmployeeId");
const cancelDeleteButton = document.getElementById("cancelDeleteButton");
const confirmDeleteButton = document.getElementById("confirmDeleteButton");


// ---------------------------------------------------
// Application state
// ---------------------------------------------------

let employees = [];
let editingEmployeeId = null;
let employeeIdToDelete = null;
let messageTimer = null;


// ---------------------------------------------------
// API helper
// ---------------------------------------------------

async function apiRequest(url, options = {}) {
    const response = await fetch(url, options);

    let data;

    try {
        data = await response.json();
    } catch (error) {
        data = {};
    }

    if (!response.ok) {
        let message = "Something went wrong.";

        // Handles normal FastAPI errors
        if (typeof data.detail === "string") {
            message = data.detail;
        }

        // Handles Pydantic validation errors
        if (Array.isArray(data.detail)) {
            message = data.detail
                .map((error) => {
                    const field = error.loc[error.loc.length - 1];
                    return `${field}: ${error.msg}`;
                })
                .join(", ");
        }

        throw new Error(message);
    }

    return data;
}


// ---------------------------------------------------
// Load employees
// ---------------------------------------------------

async function loadEmployees() {
    try {
        refreshButton.disabled = true;
        refreshButton.textContent = "Loading...";

        const data = await apiRequest(API_URL);

        employees = data.employees;
        renderEmployees(employees);
    } catch (error) {
        showMessage(error.message, "error");
    } finally {
        refreshButton.disabled = false;
        refreshButton.textContent = "Refresh";
    }
}


// ---------------------------------------------------
// Display employees in the table
// ---------------------------------------------------

function renderEmployees(employeeData) {
    employeeTableBody.innerHTML = "";
    employeeCount.textContent = employeeData.length;

    if (employeeData.length === 0) {
        emptyState.classList.remove("hidden");
        return;
    }

    emptyState.classList.add("hidden");

    employeeData.forEach((employee) => {
        const row = document.createElement("tr");

        row.innerHTML = `
            <td>${escapeHtml(employee.emp_id)}</td>
            <td>${escapeHtml(employee.name)}</td>
            <td>${escapeHtml(employee.age)}</td>
            <td>${formatSalary(employee.salary)}</td>
            <td>${escapeHtml(employee.designation)}</td>
            <td>
                <div class="action-buttons">
                    <button
                        type="button"
                        class="button edit-button"
                        data-action="edit"
                        data-id="${employee.emp_id}"
                    >
                        Edit
                    </button>

                    <button
                        type="button"
                        class="button small-delete-button"
                        data-action="delete"
                        data-id="${employee.emp_id}"
                    >
                        Delete
                    </button>
                </div>
            </td>
        `;

        employeeTableBody.appendChild(row);
    });
}


// ---------------------------------------------------
// Add or update employee
// ---------------------------------------------------

employeeForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    const employeeData = {
        name: nameInput.value.trim(),
        age: Number(ageInput.value),
        salary: Number(salaryInput.value),
        designation: designationInput.value.trim()
    };

    let url = API_URL;
    let method = "POST";

    if (editingEmployeeId === null) {
        employeeData.emp_id = Number(empIdInput.value);
    } else {
        url = `${API_URL}/${editingEmployeeId}`;
        method = "PUT";
    }

    try {
        submitButton.disabled = true;

        submitButton.textContent =
            editingEmployeeId === null
                ? "Adding..."
                : "Updating...";

        const data = await apiRequest(url, {
            method: method,
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(employeeData)
        });

        showMessage(data.message, "success");
        resetForm();
        await loadEmployees();
    } catch (error) {
        showMessage(error.message, "error");
    } finally {
        submitButton.disabled = false;

        submitButton.textContent =
            editingEmployeeId === null
                ? "Add Employee"
                : "Update Employee";
    }
});


// ---------------------------------------------------
// Edit and delete button handling
// ---------------------------------------------------

employeeTableBody.addEventListener("click", function (event) {
    const clickedButton = event.target.closest("button");

    if (!clickedButton) {
        return;
    }

    const employeeId = Number(clickedButton.dataset.id);
    const action = clickedButton.dataset.action;

    if (action === "edit") {
        startEditing(employeeId);
    }

    if (action === "delete") {
        openDeleteModal(employeeId);
    }
});


// ---------------------------------------------------
// Edit employee
// ---------------------------------------------------

function startEditing(employeeId) {
    const employee = employees.find(
        (item) => item.emp_id === employeeId
    );

    if (!employee) {
        showMessage("Employee could not be found.", "error");
        return;
    }

    editingEmployeeId = employee.emp_id;

    empIdInput.value = employee.emp_id;
    nameInput.value = employee.name;
    ageInput.value = employee.age;
    salaryInput.value = employee.salary;
    designationInput.value = employee.designation;

    // Employee ID is the primary key, so it is not editable.
    empIdInput.disabled = true;

    formTitle.textContent = `Update Employee ${employee.emp_id}`;
    submitButton.textContent = "Update Employee";
    cancelButton.classList.remove("hidden");

    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });

    nameInput.focus();
}


// ---------------------------------------------------
// Reset employee form
// ---------------------------------------------------

function resetForm() {
    employeeForm.reset();

    editingEmployeeId = null;

    empIdInput.disabled = false;
    formTitle.textContent = "Add Employee";
    submitButton.textContent = "Add Employee";
    cancelButton.classList.add("hidden");
}


cancelButton.addEventListener("click", function () {
    resetForm();
});


// ---------------------------------------------------
// Delete modal
// ---------------------------------------------------

function openDeleteModal(employeeId) {
    employeeIdToDelete = employeeId;
    deleteEmployeeId.textContent = employeeId;
    deleteModal.classList.remove("hidden");
    confirmDeleteButton.focus();
}


function closeDeleteModal() {
    employeeIdToDelete = null;
    deleteModal.classList.add("hidden");
}


cancelDeleteButton.addEventListener("click", function () {
    closeDeleteModal();
});


confirmDeleteButton.addEventListener("click", async function () {
    if (employeeIdToDelete === null) {
        return;
    }

    try {
        confirmDeleteButton.disabled = true;
        confirmDeleteButton.textContent = "Deleting...";

        const data = await apiRequest(
            `${API_URL}/${employeeIdToDelete}`,
            {
                method: "DELETE"
            }
        );

        showMessage(data.message, "success");

        if (editingEmployeeId === employeeIdToDelete) {
            resetForm();
        }

        closeDeleteModal();
        await loadEmployees();
    } catch (error) {
        showMessage(error.message, "error");
    } finally {
        confirmDeleteButton.disabled = false;
        confirmDeleteButton.textContent = "Delete";
    }
});


deleteModal.addEventListener("click", function (event) {
    if (event.target === deleteModal) {
        closeDeleteModal();
    }
});


document.addEventListener("keydown", function (event) {
    if (
        event.key === "Escape" &&
        !deleteModal.classList.contains("hidden")
    ) {
        closeDeleteModal();
    }
});


// ---------------------------------------------------
// Search employees in the browser
// ---------------------------------------------------

searchInput.addEventListener("input", function () {
    const searchText = searchInput.value
        .trim()
        .toLowerCase();

    const filteredEmployees = employees.filter((employee) => {
        return (
            String(employee.emp_id).includes(searchText) ||
            employee.name.toLowerCase().includes(searchText) ||
            employee.designation.toLowerCase().includes(searchText)
        );
    });

    renderEmployees(filteredEmployees);
});


// ---------------------------------------------------
// Refresh employee data
// ---------------------------------------------------

refreshButton.addEventListener("click", function () {
    searchInput.value = "";
    loadEmployees();
});


// ---------------------------------------------------
// Utility functions
// ---------------------------------------------------

function showMessage(message, type) {
    if (messageTimer !== null) {
        clearTimeout(messageTimer);
    }

    messageBox.textContent = message;
    messageBox.className = `message ${type}`;

    messageTimer = setTimeout(() => {
        messageBox.classList.add("hidden");
    }, 4000);
}


function formatSalary(salary) {
    return new Intl.NumberFormat("en-IN", {
        style: "currency",
        currency: "INR",
        maximumFractionDigits: 2
    }).format(salary);
}


function escapeHtml(value) {
    const element = document.createElement("div");
    element.textContent = String(value);
    return element.innerHTML;
}


// Load employee data when the page opens.
document.addEventListener("DOMContentLoaded", function () {
    loadEmployees();
});