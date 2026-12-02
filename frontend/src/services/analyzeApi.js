const DEFAULT_API_BASE_URL = "http://127.0.0.1:8000";
const LOCAL_API_ERROR =
  "PasswordGuard only permits a local HTTP backend (127.0.0.1 or localhost).";

export function validateLocalApiBaseUrl(rawUrl) {
  let parsed;
  try {
    parsed = new URL(rawUrl);
  } catch {
    throw new Error(LOCAL_API_ERROR);
  }

  if (
    parsed.protocol !== "http:" ||
    (parsed.hostname !== "127.0.0.1" && parsed.hostname !== "localhost") ||
    parsed.username ||
    parsed.password ||
    parsed.search ||
    parsed.hash
  ) {
    throw new Error(LOCAL_API_ERROR);
  }

  return `${parsed.protocol}//${parsed.host}`;
}

export async function analyzePassword(
  password,
  baseUrl = import.meta.env.VITE_API_BASE_URL || DEFAULT_API_BASE_URL
) {
  const safeBaseUrl = validateLocalApiBaseUrl(baseUrl);

  let response;
  try {
    response = await fetch(`${safeBaseUrl}/api/v1/analyze`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ password }),
    });
  } catch {
    throw new Error(
      "Unable to reach the local PasswordGuard backend. Ensure the FastAPI server is running."
    );
  }

  if (!response.ok) {
    if (response.status === 413) {
      throw new Error("The submitted input exceeds the maximum allowed size.");
    }
    if (response.status === 422) {
      throw new Error("Please enter a valid non-empty password (max 256 characters).");
    }
    throw new Error("Password analysis failed. Please try again.");
  }

  return response.json();
}
