import { validateLocalApiBaseUrl } from "./analyzeApi";

const DEFAULT_API_BASE_URL = "http://127.0.0.1:8000";

function getSafeBaseUrl(baseUrl) {
  return validateLocalApiBaseUrl(
    baseUrl || import.meta.env.VITE_API_BASE_URL || DEFAULT_API_BASE_URL
  );
}

export async function fetchHistory(limit = 100, baseUrl) {
  const safeBaseUrl = getSafeBaseUrl(baseUrl);
  let response;
  try {
    response = await fetch(`${safeBaseUrl}/api/v1/history?limit=${limit}`, {
      method: "GET",
    });
  } catch {
    throw new Error("Unable to load analysis history from the local backend.");
  }
  if (!response.ok) {
    throw new Error("Unable to load analysis history.");
  }
  return response.json();
}

export async function deleteHistoryRecord(recordId, baseUrl) {
  const safeBaseUrl = getSafeBaseUrl(baseUrl);
  let response;
  try {
    response = await fetch(`${safeBaseUrl}/api/v1/history/${recordId}`, {
      method: "DELETE",
    });
  } catch {
    throw new Error("Unable to delete history record.");
  }
  if (!response.ok) {
    throw new Error("Unable to delete history record.");
  }
  return response.json();
}

export async function clearAllHistory(baseUrl) {
  const safeBaseUrl = getSafeBaseUrl(baseUrl);
  let response;
  try {
    response = await fetch(`${safeBaseUrl}/api/v1/history`, {
      method: "DELETE",
    });
  } catch {
    throw new Error("Unable to clear analysis history.");
  }
  if (!response.ok) {
    throw new Error("Unable to clear analysis history.");
  }
  return response.json();
}
