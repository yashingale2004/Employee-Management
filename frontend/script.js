// ---------------------------------------------------
// Backend API URL
// ---------------------------------------------------

// OPTION 1: Use this when FastAPI is running locally.
// const API_BASE_URL = "http://127.0.0.1:8000";

// OPTION 2: Use your Render backend URL after deployment.
// Replace this example with your actual Render backend URL.
const API_BASE_URL = "https://employee-management-1-q3bx.onrender.com";

// Do not add a trailing slash to API_BASE_URL.
const API_URL = `${API_BASE_URL}/api/employees`;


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

const employeeTableBody = document.getElementById(
    "employeeTableBody"
);

const employeeCount = document.getElementById("employeeCount");
const emptyState = document.getElementById("emptyState");
const searchInput = document.getElementById("searchInput");
const messageBox = document.getElementById("messageBox");

const deleteModal = document.getElementById("deleteModal");

const deleteEmployeeId = document.getElementById(
    "deleteEmployeeId"
);

const cancelDeleteButton = document.getElementById(
    "cancelDeleteButton"
);

const confirmDeleteButton = document.getElementById(
    "confirmDeleteButton"
);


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
    let response;

    try {
        response = await fetch(url, options);
    } catch (error) {
        throw new Error(
            "Cannot connect to the backend. Check whether the " +
            "FastAPI server is running and confirm the API URL."
        );
    }

    let data = {};

    try {
        data = await response.json();
    } catch (error) {
        data = {};
    }

    if (!response.ok) {
        let message = `Request failed with status ${response.status}.`;

        // Handles normal FastAPI errors.
        if (typeof data.detail === "string") {
            message = data.detail;
        }

        // Handles FastAPI/Pydantic validation errors.
        if (Array.isArray(data.detail)) {
            message = data.detail
                .map((validationError) => {
                    const location = validationError.loc || [];
                    const field = location[location.length - 1];

                    return `${field}: ${validationError.msg}`;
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

        employees = Array.isArray(data.employees)
            ? data.employees
            : [];

        renderEmployees(employees);
    } catch (error) {
        employees = [];
        renderEmployees(employees);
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
                        data-id="${escapeHtml(employee.emp_id)}"
                    >
                        Edit
                    </button>

                    <button
                        type="button"
                        class="button small-delete-button"
                        data-action="delete"
                        data-id="${escapeHtml(employee.emp_id)}"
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

employeeForm.addEventListener(
    "submit",
    async function (event) {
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

            searchInput.value = "";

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
    }
);


// ---------------------------------------------------
// Edit and delete button handling
// ---------------------------------------------------

employeeTableBody.addEventListener(
    "click",
    function (event) {
        const clickedButton = event.target.closest("button");

        if (!clickedButton) {
            return;
        }

        const employeeId = Number(clickedButton.dataset.id);
        const action = clickedButton.dataset.action;

        if (!Number.isInteger(employeeId) || employeeId <= 0) {
            showMessage("Invalid employee ID.", "error");
            return;
        }

        if (action === "edit") {
            startEditing(employeeId);
        }

        if (action === "delete") {
            openDeleteModal(employeeId);
        }
    }
);


// ---------------------------------------------------
// Edit employee
// ---------------------------------------------------

function startEditing(employeeId) {
    const employee = employees.find(
        (item) => item.emp_id === employeeId
    );

    if (!employee) {
        showMessage(
            "Employee could not be found.",
            "error"
        );

        return;
    }

    editingEmployeeId = employee.emp_id;

    empIdInput.value = employee.emp_id;
    nameInput.value = employee.name;
    ageInput.value = employee.age;
    salaryInput.value = employee.salary;
    designationInput.value = employee.designation;

    // Employee ID is the primary key,
    // so it is not editable during an update.
    empIdInput.disabled = true;

    formTitle.textContent =
        `Update Employee ${employee.emp_id}`;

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


cancelDeleteButton.addEventListener(
    "click",
    function () {
        closeDeleteModal();
    }
);


confirmDeleteButton.addEventListener(
    "click",
    async function () {
        if (employeeIdToDelete === null) {
            return;
        }

        // Store it locally because closeDeleteModal()
        // sets employeeIdToDelete back to null.
        const deletingEmployeeId = employeeIdToDelete;

        try {
            confirmDeleteButton.disabled = true;
            confirmDeleteButton.textContent = "Deleting...";

            const data = await apiRequest(
                `${API_URL}/${deletingEmployeeId}`,
                {
                    method: "DELETE"
                }
            );

            showMessage(data.message, "success");

            if (editingEmployeeId === deletingEmployeeId) {
                resetForm();
            }

            closeDeleteModal();

            searchInput.value = "";

            await loadEmployees();
        } catch (error) {
            showMessage(error.message, "error");
        } finally {
            confirmDeleteButton.disabled = false;
            confirmDeleteButton.textContent = "Delete";
        }
    }
);


// Close the modal when the user clicks its background.
deleteModal.addEventListener(
    "click",
    function (event) {
        if (event.target === deleteModal) {
            closeDeleteModal();
        }
    }
);


// Close the modal when the user presses Escape.
document.addEventListener(
    "keydown",
    function (event) {
        if (
            event.key === "Escape" &&
            !deleteModal.classList.contains("hidden")
        ) {
            closeDeleteModal();
        }
    }
);


// ---------------------------------------------------
// Search employees in the browser
// ---------------------------------------------------

searchInput.addEventListener(
    "input",
    function () {
        const searchText = searchInput.value
            .trim()
            .toLowerCase();

        const filteredEmployees = employees.filter(
            (employee) => {
                const employeeId = String(employee.emp_id);
                const employeeName = String(
                    employee.name || ""
                ).toLowerCase();

                const employeeDesignation = String(
                    employee.designation || ""
                ).toLowerCase();

                return (
                    employeeId.includes(searchText) ||
                    employeeName.includes(searchText) ||
                    employeeDesignation.includes(searchText)
                );
            }
        );

        renderEmployees(filteredEmployees);
    }
);


// ---------------------------------------------------
// Refresh employee data
// ---------------------------------------------------

refreshButton.addEventListener(
    "click",
    function () {
        searchInput.value = "";

        loadEmployees();
    }
);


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
    const numericSalary = Number(salary);

    if (!Number.isFinite(numericSalary)) {
        return "Invalid salary";
    }

    return new Intl.NumberFormat("en-IN", {
        style: "currency",
        currency: "INR",
        maximumFractionDigits: 2
    }).format(numericSalary);
}


function escapeHtml(value) {
    const element = document.createElement("div");

    element.textContent = String(value);

    return element.innerHTML;
}


// ---------------------------------------------------
// Start application
// ---------------------------------------------------

// Load employee data when the HTML page opens.
document.addEventListener(
    "DOMContentLoaded",
    function () {
        loadEmployees();
    }
);