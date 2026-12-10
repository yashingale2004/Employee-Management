// ---------------------------------------------------
// General API helper
// ---------------------------------------------------

export async function apiRequest(url, options = {}) {
    let response;

    try {
        response = await fetch(url, options);
    } catch (error) {
        throw new Error(
            "Cannot connect to the backend. " +
            "Check whether the FastAPI server is running " +
            "and confirm the API URL."
        );
    }

    let data = {};

    try {
        data = await response.json();
    } catch (error) {
        data = {};
    }

    if (!response.ok) {
        let message =
            `Request failed with status ${response.status}.`;

        // Handles normal FastAPI errors.
        if (typeof data.detail === "string") {
            message = data.detail;
        }

        // Handles FastAPI/Pydantic validation errors.
        if (Array.isArray(data.detail)) {
            message = data.detail
                .map((validationError) => {
                    const location =
                        validationError.loc || [];

                    const field =
                        location[location.length - 1];

                    return `${field}: ${validationError.msg}`;
                })
                .join(", ");
        }

        throw new Error(message);
    }

    return data;
}