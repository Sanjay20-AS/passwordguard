import { useEffect, useState } from "react";
import { analyzePassword } from "./services/analyzeApi";
import {
  clearAllHistory,
  deleteHistoryRecord,
  fetchHistory,
} from "./services/historyApi";

const CLASSIFICATION_META = {
  "VERY WEAK": { tone: "danger", label: "Very Weak — High risk of rapid guessing" },
  WEAK: { tone: "danger", label: "Weak — Vulnerable to common attacks" },
  MODERATE: { tone: "warning", label: "Moderate — Could be stronger" },
  STRONG: { tone: "success", label: "Strong — Good resistance to common attacks" },
  "VERY STRONG": { tone: "success", label: "Very Strong — High resistance to common attacks" },
};

function getClassificationMeta(classification) {
  return (
    CLASSIFICATION_META[classification] || {
      tone: "warning",
      label: "Heuristic strength classification",
    }
  );
}

function App() {
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);
  const [historyWarning, setHistoryWarning] = useState("");

  const [history, setHistory] = useState([]);
  const [historyLoading, setHistoryLoading] = useState(true);
  const [historyError, setHistoryError] = useState("");
  const [historyNotice, setHistoryNotice] = useState("");
  const [confirmClear, setConfirmClear] = useState(false);

  async function loadHistory() {
    setHistoryLoading(true);
    setHistoryError("");
    try {
      const data = await fetchHistory();
      setHistory(Array.isArray(data?.records) ? data.records : []);
    } catch (err) {
      setHistoryError(
        err instanceof Error ? err.message : "Unable to load analysis history."
      );
    } finally {
      setHistoryLoading(false);
    }
  }

  useEffect(() => {
    loadHistory();
  }, []);

  async function handleSubmit(event) {
    event.preventDefault();
    if (loading) {
      return;
    }

    if (!password || password.trim().length === 0) {
      setError("Please enter a non-empty password to analyze.");
      return;
    }

    setError("");
    setHistoryWarning("");
    setResult(null);
    setLoading(true);

    try {
      const data = await analyzePassword(password);
      setResult(data);
      setPassword("");
      setShowPassword(false);
      if (data.history_saved === false) {
        setHistoryWarning(
          "Analysis succeeded, but the aggregate history record could not be saved."
        );
      } else {
        loadHistory();
      }
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to analyze password. Please try again."
      );
    } finally {
      setLoading(false);
    }
  }

  async function handleDeleteRecord(recordId) {
    setHistoryError("");
    setHistoryNotice("");
    try {
      await deleteHistoryRecord(recordId);
      setHistory((prev) => prev.filter((item) => item.id !== recordId));
      setHistoryNotice("History record deleted.");
    } catch (err) {
      setHistoryError(
        err instanceof Error ? err.message : "Unable to delete history record."
      );
    }
  }

  async function handleClearAll() {
    setHistoryError("");
    setHistoryNotice("");
    try {
      await clearAllHistory();
      setHistory([]);
      setConfirmClear(false);
      setHistoryNotice("All history records cleared.");
    } catch (err) {
      setHistoryError(
        err instanceof Error ? err.message : "Unable to clear analysis history."
      );
    }
  }

  const classMeta = result ? getClassificationMeta(result.classification) : null;

  return (
    <div className="app-shell">
      <header className="site-header">
        <div className="brand">
          <svg
            className="brand-icon"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            aria-hidden="true"
          >
            <path d="M12 2l7 4v6c0 5-3.5 9.5-7 10-3.5-.5-7-5-7-10V6l7-4z" />
            <path d="M9 12l2 2 4-4" />
          </svg>
          <div>
            <span className="brand-name">PasswordGuard</span>
            <p className="brand-subtitle">Local-First Cybersecurity Analysis</p>
          </div>
        </div>
        <span className="local-badge">100% Local Processing</span>
      </header>

      <main className="dashboard">
        <section className="hero-panel">
          <h1>Password Security Analyzer</h1>
          <p className="privacy-note">
            Passwords are analyzed in memory on your local machine only. Nothing
            is logged, stored, or transmitted externally.
          </p>
        </section>

        <section className="card input-card" aria-labelledby="input-heading">
          <h2 id="input-heading" className="sr-only">
            Password Input
          </h2>
          <form onSubmit={handleSubmit} noValidate>
            <label htmlFor="password-input" className="input-label">
              Enter password to analyze
            </label>
            <div className="input-row">
              <div className="password-field-wrap">
                <input
                  id="password-input"
                  type={showPassword ? "text" : "password"}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Enter a password or passphrase..."
                  autoComplete="off"
                  spellCheck="false"
                  disabled={loading}
                  aria-describedby="input-privacy-hint"
                />
                <button
                  type="button"
                  className="toggle-btn"
                  onClick={() => setShowPassword((prev) => !prev)}
                  aria-label={showPassword ? "Hide password" : "Show password"}
                  aria-pressed={showPassword}
                  disabled={loading}
                >
                  {showPassword ? "Hide" : "Show"}
                </button>
              </div>
              <button
                type="submit"
                className="analyze-btn"
                disabled={loading}
              >
                {loading ? "Analyzing..." : "Analyze Password"}
              </button>
            </div>
            <p id="input-privacy-hint" className="input-hint">
              The input field clears automatically after analysis.
            </p>
          </form>

          {error && (
            <div className="alert alert-danger" role="alert">
              {error}
            </div>
          )}

          {historyWarning && (
            <div className="alert alert-warning" role="status">
              {historyWarning}
            </div>
          )}
        </section>

        {!result && !loading && (
          <section className="card intro-card" aria-label="Getting started">
            <h2>Ready to Analyze</h2>
            <p className="muted-text">
              Submit a password above to inspect its heuristic strength score,
              guessability estimate, pattern detections, and actionable security
              recommendations.
            </p>
          </section>
        )}

        {loading && (
          <section className="card loading-card" aria-live="polite">
            <p className="loading-text">
              Running local pattern, dictionary, and guessability checks...
            </p>
          </section>
        )}

        {result && (
          <>
            <div className="overview-grid">
              <section className="card score-card" aria-labelledby="score-heading">
                <h2 id="score-heading">Strength Overview</h2>
                <div className="score-header">
                  <div className="score-value">
                    <span className="score-number">{result.score}</span>
                    <span className="score-max">/ 100</span>
                  </div>
                  <span className={`class-badge tone-${classMeta.tone}`}>
                    {result.classification}
                  </span>
                </div>
                <div
                  className="progress-track"
                  role="progressbar"
                  aria-valuenow={result.score}
                  aria-valuemin={0}
                  aria-valuemax={100}
                  aria-label="Password strength score"
                >
                  <div
                    className={`progress-fill tone-${classMeta.tone}`}
                    style={{ width: `${result.score}%` }}
                  />
                </div>
                <p className="muted-text">{classMeta.label}</p>
                {result.scoring_limited && (
                  <div className="alert alert-warning" role="status">
                    Score is limited (capped at 59) because the offline
                    guessability analyzer is unavailable.
                  </div>
                )}
              </section>

              <section className="card estimate-card" aria-labelledby="estimate-heading">
                <h2 id="estimate-heading">Guessability Estimate</h2>
                {result.estimate?.available ? (
                  <div className="estimate-metric">
                    <span className="metric-number">
                      {result.estimate.estimated_guesswork_bits}
                    </span>
                    <span className="metric-unit">estimated guesswork bits</span>
                  </div>
                ) : (
                  <p className="status-pill tone-warning">
                    Estimate Unavailable
                  </p>
                )}
                <p className="muted-text">{result.estimate?.explanation}</p>
                <p className="disclaimer-text">
                  Model-based heuristic only — not guaranteed Shannon entropy or
                  actual cracking time.
                </p>
              </section>
            </div>

            <section className="analysis-section" aria-labelledby="checks-heading">
              <h2 id="checks-heading">Detailed Security Analysis</h2>
              <div className="checks-grid">
                <article className="card check-card">
                  <h3>Password Length</h3>
                  <p className="check-stat">
                    {result.length?.length ?? 0} characters
                  </p>
                  <span
                    className={`status-pill tone-${
                      result.length?.detected ? "danger" : "success"
                    }`}
                  >
                    {result.length?.detected ? "Too Short" : "Adequate Length"}
                  </span>
                </article>

                <article className="card check-card">
                  <h3>Character Diversity</h3>
                  <p className="check-stat">
                    {result.character_diversity?.diversity_count ?? 0} / 4 classes
                  </p>
                  <span
                    className={`status-pill tone-${
                      result.character_diversity?.detected ? "warning" : "success"
                    }`}
                  >
                    {result.character_diversity?.detected
                      ? "Low Diversity"
                      : "Diverse"}
                  </span>
                </article>

                <article className="card check-card">
                  <h3>Common Password</h3>
                  <p className="check-stat">
                    {result.common_password?.dataset_available
                      ? "Local dataset checked"
                      : "Dataset unavailable"}
                  </p>
                  <span
                    className={`status-pill tone-${
                      result.common_password?.detected ? "danger" : "success"
                    }`}
                  >
                    {result.common_password?.detected
                      ? "Detected"
                      : "Not Detected"}
                  </span>
                </article>

                <article className="card check-card">
                  <h3>Repetition</h3>
                  <p className="check-stat">
                    Char runs: {result.repetition?.repeated_char_runs ?? 0} |
                    Seq runs: {result.repetition?.repeated_sequence_runs ?? 0}
                  </p>
                  <span
                    className={`status-pill tone-${
                      result.repetition?.detected ? "warning" : "success"
                    }`}
                  >
                    {result.repetition?.detected ? "Detected" : "Not Detected"}
                  </span>
                </article>

                <article className="card check-card">
                  <h3>Sequential Patterns</h3>
                  <p className="check-stat">
                    Alpha: {result.sequence?.alphabetic_sequences ?? 0} |
                    Numeric: {result.sequence?.numeric_sequences ?? 0}
                  </p>
                  <span
                    className={`status-pill tone-${
                      result.sequence?.detected ? "warning" : "success"
                    }`}
                  >
                    {result.sequence?.detected ? "Detected" : "Not Detected"}
                  </span>
                </article>

                <article className="card check-card">
                  <h3>Keyboard Patterns</h3>
                  <p className="check-stat">
                    Matches: {result.keyboard_pattern?.pattern_matches ?? 0}
                  </p>
                  <span
                    className={`status-pill tone-${
                      result.keyboard_pattern?.detected ? "warning" : "success"
                    }`}
                  >
                    {result.keyboard_pattern?.detected
                      ? "Detected"
                      : "Not Detected"}
                  </span>
                </article>

                <article className="card check-card">
                  <h3>Dictionary Words</h3>
                  <p className="check-stat">
                    Matches: {result.dictionary?.word_matches ?? 0}
                  </p>
                  <span
                    className={`status-pill tone-${
                      result.dictionary?.detected ? "warning" : "success"
                    }`}
                  >
                    {result.dictionary?.detected ? "Detected" : "Not Detected"}
                  </span>
                </article>

                <article className="card check-card">
                  <h3>Personal Info Overlap</h3>
                  <p className="check-stat">
                    {result.personal_info?.enabled
                      ? "Context checked"
                      : "No context supplied"}
                  </p>
                  <span
                    className={`status-pill tone-${
                      !result.personal_info?.enabled
                        ? "neutral"
                        : result.personal_info?.detected
                        ? "danger"
                        : "success"
                    }`}
                  >
                    {!result.personal_info?.enabled
                      ? "Not Performed"
                      : result.personal_info?.detected
                      ? "Detected"
                      : "Not Detected"}
                  </span>
                </article>
              </div>
            </section>

            <div className="bottom-grid">
              <section className="card rec-card" aria-labelledby="rec-heading">
                <h2 id="rec-heading">Security Recommendations</h2>
                {result.recommendations?.length ? (
                  <ul className="rec-list">
                    {result.recommendations.map((rec, idx) => (
                      <li key={`${rec.category}-${idx}`} className="rec-item">
                        <span className={`priority-tag priority-${rec.priority}`}>
                          {rec.priority.toUpperCase()}
                        </span>
                        <div>
                          <span className="rec-category">{rec.category}</span>
                          <p>{rec.message}</p>
                        </div>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="muted-text">No recommendations returned.</p>
                )}
              </section>

              <section className="card guidance-card" aria-labelledby="guidance-heading">
                <h2 id="guidance-heading">Passphrase Guidance</h2>
                <ul className="guidance-list">
                  {(result.passphrase_guidance || []).map((tip, idx) => (
                    <li key={idx}>{tip}</li>
                  ))}
                </ul>
              </section>
            </div>
          </>
        )}

        <section className="card history-card" aria-labelledby="history-heading">
          <div className="history-header">
            <div>
              <h2 id="history-heading">Password Analysis History</h2>
              <p className="muted-text">
                Stores only aggregate metadata (up to 100 most recent records).
                Passwords and personal info are never saved.
              </p>
            </div>
            {history.length > 0 && (
              <div className="history-actions">
                {!confirmClear ? (
                  <button
                    type="button"
                    className="danger-outline-btn"
                    onClick={() => setConfirmClear(true)}
                  >
                    Clear All History
                  </button>
                ) : (
                  <div className="confirm-group" role="group" aria-label="Confirm clear all history">
                    <button
                      type="button"
                      className="danger-btn"
                      onClick={handleClearAll}
                    >
                      Confirm Clear All
                    </button>
                    <button
                      type="button"
                      className="secondary-btn"
                      onClick={() => setConfirmClear(false)}
                    >
                      Cancel
                    </button>
                  </div>
                )}
              </div>
            )}
          </div>

          {historyNotice && (
            <div className="alert alert-success" role="status">
              {historyNotice}
            </div>
          )}

          {historyError && (
            <div className="alert alert-danger" role="alert">
              {historyError}
            </div>
          )}

          {historyLoading ? (
            <p className="muted-text">Loading analysis history...</p>
          ) : history.length === 0 ? (
            <p className="muted-text">No analysis history recorded yet.</p>
          ) : (
            <ul className="history-list">
              {history.map((item) => {
                const flags = [
                  item.common_password_detected && "Common",
                  item.repetition_detected && "Repetition",
                  item.sequence_detected && "Sequence",
                  item.keyboard_detected && "Keyboard",
                  item.dictionary_detected && "Dictionary",
                  item.scoring_limited && "Limited",
                ].filter(Boolean);
                return (
                  <li key={item.id} className="history-item">
                    <div className="history-main">
                      <div className="history-top">
                        <span className="history-score">
                          Score: {item.score}/100 ({item.classification})
                        </span>
                        <span className="history-time">{item.created_at}</span>
                      </div>
                      <p className="history-meta">
                        Length: {item.password_length} | Diversity: {item.diversity_count}/4
                        {flags.length > 0 ? ` | Flags: ${flags.join(", ")}` : " | No flags"}
                      </p>
                    </div>
                    <button
                      type="button"
                      className="secondary-btn"
                      onClick={() => handleDeleteRecord(item.id)}
                      aria-label={`Delete history record ${item.id}`}
                    >
                      Delete
                    </button>
                  </li>
                );
              })}
            </ul>
          )}
        </section>
      </main>

      <footer className="site-footer">
        <p>
          PasswordGuard runs locally on 127.0.0.1. Results are heuristic and do
          not guarantee real-world password security.
        </p>
      </footer>
    </div>
  );
}

export default App;
