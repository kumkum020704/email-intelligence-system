/**
 * emailApi.js
 * -----------
 * Centralized API layer for the Email Intelligence System.
 * All calls go to the FastAPI backend at localhost:8000.
 */

const BASE_URL = "http://localhost:8000";

/**
 * Perform a full analysis of an email (category, priority, sentiment, summary, intent).
 * @param {string} subject - Email subject
 * @param {string} body    - Email body
 * @returns {Promise<Object>} - Full analysis response object
 */
export async function analyzeEmail(subject, body) {
  const response = await fetch(`${BASE_URL}/analyze-email`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ subject, body }),
  });

  if (!response.ok) {
    const err = await response.json().catch(() => ({ detail: "Unknown error" }));
    throw new Error(err.detail || `HTTP ${response.status}`);
  }

  return response.json();
}

/**
 * Check if the backend server and models are ready.
 * @returns {Promise<Object>} - Health response
 */
export async function checkHealth() {
  const response = await fetch(`${BASE_URL}/health`);
  if (!response.ok) throw new Error("Backend not reachable");
  return response.json();
}
