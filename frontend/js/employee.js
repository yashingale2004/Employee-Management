import {
    EMPLOYEE_API_URL
} from "./config.js";

import {
    employeeForm,
    empIdInput,
    nameInput,
    ageInput,
    salaryInput,
    designationInput,
    formTitle,
    submitButton,
    cancelButton,
    refreshButton,
    employeeTableBody,
    employeeCount,
    emptyState,
    searchInput,
    deleteModal,
    deleteEmployeeId,
    cancelDeleteButton,
    confirmDeleteButton
} from "./elements.js";

import {
    employees,
    editingEmployeeId,
    employeeIdToDelete,
    setEmployees,
    setEditingEmployeeId,
    setEmployeeIdToDelete
} from "./state.js";

import {
    apiRequest
} from "./api.js";

import {
    showMessage,
    formatSalary,
    escapeHtml
} from "./utilities.js";


// ---------------------------------------------------
// Load employees
// ---------------------------------------------------

export async function loadEmployees() {
    try {
        refreshButton.disabled = true;
        refreshButton.textContent = "Loading...";

        const data = await apiRequest(
            EMPLOYEE_API_URL
        );

        const employeeData =
            Array.isArray(data.employees)
                ? data.employees
                : [];

        setEmployees(employeeData);

        renderEmployees(employeeData);
    } catch (error) {
        setEmployees([]);

        renderEmployees([]);

        showMessage(
            error.message,
            "error"
        );
    } finally {
        refreshButton.disabled = false;
        refreshButton.textContent = "Refresh";
    }
}


// ---------------------------------------------------
// Display employees in table
// ---------------------------------------------------

export function renderEmployees(employeeData) {
    employeeTableBody.innerHTML = "";

    employeeCount.textContent =
        employeeData.length;

    if (employeeData.length === 0) {
        emptyState.classList.remove("hidden");
        return;
    }

    emptyState.classList.add("hidden");

    employeeData.forEach((employee) => {
        const row = document.createElement("tr");

        row.innerHTML = `
            <td>
                ${escapeHtml(employee.emp_id)}
            </td>

            <td>
                ${escapeHtml(employee.name)}
            </td>

            <td>
                ${escapeHtml(employee.age)}
            </td>

            <td>
                ${formatSalary(employee.salary)}
            </td>

            <td>
                ${escapeHtml(employee.designation)}
            </td>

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

async function handleEmployeeFormSubmit(event) {
    event.preventDefault();

    const employeeData = {
        name: nameInput.value.trim(),
        age: Number(ageInput.value),
        salary: Number(salaryInput.value),
        designation: designationInput.value.trim()
    };

    let url = EMPLOYEE_API_URL;
    let method = "POST";

    if (editingEmployeeId === null) {
        employeeData.emp_id =
            Number(empIdInput.value);
    } else {
        url =
            `${EMPLOYEE_API_URL}/${editingEmployeeId}`;

        method = "PUT";
    }

    try {
        submitButton.disabled = true;

        submitButton.textContent =
            editingEmployeeId === null
                ? "Adding..."
                : "Updating...";

        const data = await apiRequest(
            url,
            {
                method: method,

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(employeeData)
            }
        );

        showMessage(
            data.message,
            "success"
        );

        resetForm();

        searchInput.value = "";

        await loadEmployees();
    } catch (error) {
        showMessage(
            error.message,
            "error"
        );
    } finally {
        submitButton.disabled = false;

        submitButton.textContent =
            editingEmployeeId === null
                ? "Add Employee"
                : "Update Employee";
    }
}


// ---------------------------------------------------
// Employee table button handling
// ---------------------------------------------------

function handleEmployeeTableClick(event) {
    const clickedButton =
        event.target.closest("button");

    if (!clickedButton) {
        return;
    }

    const employeeId =
        Number(clickedButton.dataset.id);

    const action =
        clickedButton.dataset.action;

    if (
        !Number.isInteger(employeeId) ||
        employeeId <= 0
    ) {
        showMessage(
            "Invalid employee ID.",
            "error"
        );

        return;
    }

    if (action === "edit") {
        startEditing(employeeId);
    }

    if (action === "delete") {
        openDeleteModal(employeeId);
    }
}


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

    setEditingEmployeeId(employee.emp_id);

    empIdInput.value = employee.emp_id;
    nameInput.value = employee.name;
    ageInput.value = employee.age;
    salaryInput.value = employee.salary;

    designationInput.value =
        employee.designation;

    // Employee ID is the primary key.
    empIdInput.disabled = true;

    formTitle.textContent =
        `Update Employee ${employee.emp_id}`;

    submitButton.textContent =
        "Update Employee";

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

    setEditingEmployeeId(null);

    empIdInput.disabled = false;

    formTitle.textContent =
        "Add Employee";

    submitButton.textContent =
        "Add Employee";

    cancelButton.classList.add("hidden");
}


// ---------------------------------------------------
// Open delete modal
// ---------------------------------------------------

function openDeleteModal(employeeId) {
    setEmployeeIdToDelete(employeeId);

    deleteEmployeeId.textContent =
        employeeId;

    deleteModal.classList.remove("hidden");

    confirmDeleteButton.focus();
}


// ---------------------------------------------------
// Close delete modal
// ---------------------------------------------------

function closeDeleteModal() {
    setEmployeeIdToDelete(null);

    deleteModal.classList.add("hidden");
}


// ---------------------------------------------------
// Confirm employee deletion
// ---------------------------------------------------

async function confirmEmployeeDelete() {
    if (employeeIdToDelete === null) {
        return;
    }

    // Save ID because closeDeleteModal resets it.
    const deletingEmployeeId =
        employeeIdToDelete;

    try {
        confirmDeleteButton.disabled = true;

        confirmDeleteButton.textContent =
            "Deleting...";

        const data = await apiRequest(
            `${EMPLOYEE_API_URL}/${deletingEmployeeId}`,
            {
                method: "DELETE"
            }
        );

        showMessage(
            data.message,
            "success"
        );

        if (
            editingEmployeeId === deletingEmployeeId
        ) {
            resetForm();
        }

        closeDeleteModal();

        searchInput.value = "";

        await loadEmployees();
    } catch (error) {
        showMessage(
            error.message,
            "error"
        );
    } finally {
        confirmDeleteButton.disabled = false;

        confirmDeleteButton.textContent =
            "Delete";
    }
}


// ---------------------------------------------------
// Search employees
// ---------------------------------------------------

function searchEmployees() {
    const searchText =
        searchInput.value
            .trim()
            .toLowerCase();

    const filteredEmployees =
        employees.filter((employee) => {
            const employeeId =
                String(employee.emp_id);

            const employeeName =
                String(employee.name || "")
                    .toLowerCase();

            const employeeDesignation =
                String(employee.designation || "")
                    .toLowerCase();

            return (
                employeeId.includes(searchText) ||
                employeeName.includes(searchText) ||
                employeeDesignation.includes(searchText)
            );
        });

    renderEmployees(filteredEmployees);
}


// ---------------------------------------------------
// Refresh employee data
// ---------------------------------------------------

function refreshEmployees() {
    searchInput.value = "";

    loadEmployees();
}


// ---------------------------------------------------
// Close modal using its background
// ---------------------------------------------------

function handleDeleteModalClick(event) {
    if (event.target === deleteModal) {
        closeDeleteModal();
    }
}


// ---------------------------------------------------
// Close modal with Escape
// ---------------------------------------------------

function handleDeleteModalKeydown(event) {
    if (
        event.key === "Escape" &&
        !deleteModal.classList.contains("hidden")
    ) {
        closeDeleteModal();
    }
}


// ---------------------------------------------------
// Set up employee event listeners
// ---------------------------------------------------

export function initializeEmployeeEvents() {
    employeeForm.addEventListener(
        "submit",
        handleEmployeeFormSubmit
    );

    employeeTableBody.addEventListener(
        "click",
        handleEmployeeTableClick
    );

    cancelButton.addEventListener(
        "click",
        resetForm
    );

    cancelDeleteButton.addEventListener(
        "click",
        closeDeleteModal
    );

    confirmDeleteButton.addEventListener(
        "click",
        confirmEmployeeDelete
    );

    deleteModal.addEventListener(
        "click",
        handleDeleteModalClick
    );

    document.addEventListener(
        "keydown",
        handleDeleteModalKeydown
    );

    searchInput.addEventListener(
        "input",
        searchEmployees
    );

    refreshButton.addEventListener(
        "click",
        refreshEmployees
    );
}