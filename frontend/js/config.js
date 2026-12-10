// ---------------------------------------------------
// Backend configuration
// ---------------------------------------------------

// Use this URL when FastAPI is running locally.
// export const API_BASE_URL =
//     "http://127.0.0.1:8000";

// Render backend URL.
export const API_BASE_URL =
    "https://employee-management-1-q3bx.onrender.com";

// Employee CRUD endpoint.
export const EMPLOYEE_API_URL =
    `${API_BASE_URL}/api/employees`;

// Employee chatbot endpoint.
export const CHAT_API_URL =
    `${API_BASE_URL}/api/chat`; 