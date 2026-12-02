import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import App from "./App";

const MOCK_SUCCESS_RESPONSE = {
  score: 86,
  classification: "VERY STRONG",
  scoring_limited: false,
  history_saved: true,
  score_components: { length: 24, guessability: 40, character_diversity: 10, baseline: 10 },
  penalties: { total: 0 },
  length: { detected: false, length: 16, is_empty: false, is_short: false },
  character_diversity: { detected: false, diversity_count: 4 },
  common_password: { detected: false, dataset_available: true },
  repetition: { detected: false, repeated_char_runs: 0, repeated_sequence_runs: 0 },
  sequence: { detected: false, alphabetic_sequences: 0, numeric_sequences: 0 },
  keyboard_pattern: { detected: false, pattern_matches: 0 },
  dictionary: { detected: false, word_matches: 0 },
  personal_info: { enabled: false, detected: false, match_count: 0 },
  zxcvbn: { available: true, detected: false, zxcvbn_score: 4 },
  estimate: {
    available: true,
    guesses_log10: 11.2,
    estimated_guesswork_bits: 37.21,
    explanation: "Model-based estimate of guesswork.",
  },
  recommendations: [
    {
      priority: "low",
      category: "general",
      message: "Keep this password unique and store it in a password manager.",
    },
  ],
  passphrase_guidance: ["Use several unrelated words."],
};

const MOCK_HISTORY_RECORD = {
  id: 1,
  created_at: "2026-12-03T00:00:00+00:00",
  score: 86,
  classification: "VERY STRONG",
  password_length: 16,
  diversity_count: 4,
  common_password_detected: false,
  repetition_detected: false,
  sequence_detected: false,
  keyboard_detected: false,
  dictionary_detected: false,
  scoring_limited: false,
};

describe("PasswordGuard Dashboard", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
    localStorage.clear();
    sessionStorage.clear();
    vi.spyOn(globalThis, "fetch").mockImplementation(async (url, options) => {
      if (String(url).includes("/api/v1/history") && (!options || options.method === "GET")) {
        return { ok: true, json: async () => ({ records: [] }) };
      }
      return { ok: true, json: async () => MOCK_SUCCESS_RESPONSE };
    });
  });

  it("renders dashboard heading, initial state, and empty history", async () => {
    render(<App />);
    expect(screen.getByText("Password Security Analyzer")).toBeInTheDocument();
    expect(screen.getByText("Ready to Analyze")).toBeInTheDocument();
    await waitFor(() => {
      expect(screen.getByText("No analysis history recorded yet.")).toBeInTheDocument();
    });
  });

  it("toggles password visibility", () => {
    render(<App />);
    const input = screen.getByLabelText("Enter password to analyze");
    const toggle = screen.getByRole("button", { name: "Show password" });
    expect(input).toHaveAttribute("type", "password");
    fireEvent.click(toggle);
    expect(input).toHaveAttribute("type", "text");
    expect(screen.getByRole("button", { name: "Hide password" })).toBeInTheDocument();
  });

  it("prevents submitting empty or whitespace-only input", () => {
    render(<App />);
    const fetchCallsBefore = globalThis.fetch.mock.calls.length;
    fireEvent.click(screen.getByRole("button", { name: "Analyze Password" }));
    expect(screen.getByRole("alert")).toHaveTextContent("non-empty password");
    expect(globalThis.fetch.mock.calls.length).toBe(fetchCallsBefore);
  });

  it("submits valid input, displays results, clears input, and avoids browser storage", async () => {
    render(<App />);
    const input = screen.getByLabelText("Enter password to analyze");
    fireEvent.change(input, { target: { value: "SyntheticStrong!99" } });
    fireEvent.click(screen.getByRole("button", { name: "Analyze Password" }));

    await waitFor(() => {
      expect(screen.getByText("86")).toBeInTheDocument();
    });

    expect(screen.getByText("VERY STRONG")).toBeInTheDocument();
    expect(screen.getByText("37.21")).toBeInTheDocument();
    expect(screen.getByText("Not Performed")).toBeInTheDocument();
    expect(screen.getByText("LOW")).toBeInTheDocument();
    expect(input).toHaveValue("");
    expect(localStorage.length).toBe(0);
    expect(sessionStorage.length).toBe(0);
  });

  it("displays safe error on backend/network failure", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(async (url) => {
      if (String(url).includes("/api/v1/history")) {
        return { ok: true, json: async () => ({ records: [] }) };
      }
      throw new Error("ECONNREFUSED");
    });

    render(<App />);
    fireEvent.change(screen.getByLabelText("Enter password to analyze"), {
      target: { value: "SyntheticTest!1" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Analyze Password" }));

    await waitFor(() => {
      expect(screen.getByRole("alert")).toHaveTextContent(
        "Unable to reach the local PasswordGuard backend"
      );
    });
  });

  it("prevents duplicate submissions while loading", async () => {
    let resolveAnalyze;
    vi.spyOn(globalThis, "fetch").mockImplementation((url) => {
      if (String(url).includes("/api/v1/history")) {
        return Promise.resolve({ ok: true, json: async () => ({ records: [] }) });
      }
      return new Promise((resolve) => {
        resolveAnalyze = resolve;
      });
    });

    render(<App />);
    fireEvent.change(screen.getByLabelText("Enter password to analyze"), {
      target: { value: "SyntheticTest!1" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Analyze Password" }));

    expect(screen.getByRole("button", { name: "Analyzing..." })).toBeDisabled();
    fireEvent.click(screen.getByRole("button", { name: "Analyzing..." }));

    resolveAnalyze({ ok: true, json: async () => MOCK_SUCCESS_RESPONSE });
    await waitFor(() => expect(screen.getByText("86")).toBeInTheDocument());
  });

  it("handles scoring_limited warning and unavailable estimate", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(async (url) => {
      if (String(url).includes("/api/v1/history")) {
        return { ok: true, json: async () => ({ records: [] }) };
      }
      return {
        ok: true,
        json: async () => ({
          ...MOCK_SUCCESS_RESPONSE,
          score: 54,
          classification: "MODERATE",
          scoring_limited: true,
          estimate: {
            available: false,
            guesses_log10: null,
            estimated_guesswork_bits: null,
            explanation: "Unavailable",
          },
        }),
      };
    });

    render(<App />);
    fireEvent.change(screen.getByLabelText("Enter password to analyze"), {
      target: { value: "SyntheticTest!1" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Analyze Password" }));

    await waitFor(() => {
      expect(screen.getByText("Estimate Unavailable")).toBeInTheDocument();
      expect(screen.getByRole("status")).toHaveTextContent("capped at 59");
    });
  });

  it("loads history, deletes a record, and clears all with confirmation", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(async (url, options) => {
      if (String(url).includes("/api/v1/history/1") && options?.method === "DELETE") {
        return { ok: true, json: async () => ({ deleted: true, id: 1 }) };
      }
      if (String(url).endsWith("/api/v1/history") && options?.method === "DELETE") {
        return { ok: true, json: async () => ({ cleared: true, deleted_count: 1 }) };
      }
      if (String(url).includes("/api/v1/history")) {
        return { ok: true, json: async () => ({ records: [MOCK_HISTORY_RECORD] }) };
      }
      return { ok: true, json: async () => MOCK_SUCCESS_RESPONSE };
    });

    render(<App />);
    await waitFor(() => {
      expect(screen.getByText("Score: 86/100 (VERY STRONG)")).toBeInTheDocument();
    });

    fireEvent.click(screen.getByRole("button", { name: "Clear All History" }));
    fireEvent.click(screen.getByRole("button", { name: "Confirm Clear All" }));

    await waitFor(() => {
      expect(screen.getByText("All history records cleared.")).toBeInTheDocument();
    });
  });

  it("shows non-blocking warning when history_saved is false", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(async (url) => {
      if (String(url).includes("/api/v1/history")) {
        return { ok: true, json: async () => ({ records: [] }) };
      }
      return {
        ok: true,
        json: async () => ({ ...MOCK_SUCCESS_RESPONSE, history_saved: false }),
      };
    });

    render(<App />);
    fireEvent.change(screen.getByLabelText("Enter password to analyze"), {
      target: { value: "SyntheticStrong!99" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Analyze Password" }));

    await waitFor(() => {
      expect(screen.getByText("86")).toBeInTheDocument();
      expect(screen.getByText(/history record could not be saved/i)).toBeInTheDocument();
    });
  });

  it("displays safe error when history loading fails", async () => {
    vi.spyOn(globalThis, "fetch").mockRejectedValueOnce(new Error("ECONNREFUSED"));
    render(<App />);
    await waitFor(() => {
      expect(screen.getByRole("alert")).toHaveTextContent(
        "Unable to load analysis history from the local backend."
      );
    });
  });

  it("displays safe error and preserves record when individual deletion fails", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(async (url, options) => {
      if (String(url).includes("/api/v1/history/1") && options?.method === "DELETE") {
        return { ok: false, status: 500 };
      }
      if (String(url).includes("/api/v1/history")) {
        return { ok: true, json: async () => ({ records: [MOCK_HISTORY_RECORD] }) };
      }
      return { ok: true, json: async () => MOCK_SUCCESS_RESPONSE };
    });

    render(<App />);
    await waitFor(() => {
      expect(screen.getByText("Score: 86/100 (VERY STRONG)")).toBeInTheDocument();
    });

    fireEvent.click(screen.getByRole("button", { name: "Delete history record 1" }));
    await waitFor(() => {
      expect(screen.getByRole("alert")).toHaveTextContent("Unable to delete history record.");
    });
    expect(screen.getByText("Score: 86/100 (VERY STRONG)")).toBeInTheDocument();
  });
});
