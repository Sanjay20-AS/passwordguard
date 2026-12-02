import { useEffect, useState } from "react";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

function App() {
  const [status, setStatus] = useState("checking");
  const [message, setMessage] = useState("Checking local backend status...");

  useEffect(() => {
    let isMounted = true;

    async function checkBackendHealth() {
      try {
        const response = await fetch(`${API_BASE_URL}/api/v1/health`);
        if (!response.ok) {
          throw new Error(`HTTP ${response.status}`);
        }
        const data = await response.json();
        if (isMounted) {
          setStatus("healthy");
          setMessage(
            `${data.application} backend is ${data.status}.`
          );
        }
      } catch {
        if (isMounted) {
          setStatus("unavailable");
          setMessage(
            "Local backend is unavailable. Start the FastAPI server to verify connectivity."
          );
        }
      }
    }

    checkBackendHealth();
    return () => {
      isMounted = false;
    };
  }, []);

  return (
    <main className="container">
      <section className="card">
        <header className="header">
          <span className="badge">Phase 1 Foundation</span>
          <h1>PasswordGuard</h1>
          <p className="description">
            A local-first cybersecurity project for password strength analysis
            and security recommendations.
          </p>
        </header>

        <div className={`status-box status-${status}`} role="status">
          <span className="status-dot" aria-hidden="true" />
          <span>{message}</span>
        </div>
      </section>
    </main>
  );
}

export default App;
