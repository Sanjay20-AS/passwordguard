import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import App from "./App";

const MOCK_SUCCESS_RESPONSE = {
  score: 86,
  classification: "VERY STRONG",
  scoring_limited: false,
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

describe("PasswordGuard Dashboard", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
    localStorage.clear();
    sessionStorage.clear();
  });

  it("renders dashboard heading and initial state", () => {
    render(<App />);
    expect(screen.getByText("Password Security Analyzer")).toBeInTheDocument();
    expect(screen.getByText("Ready to Analyze")).toBeInTheDocument();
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
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    render(<App />);
    fireEvent.click(screen.getByRole("button", { name: "Analyze Password" }));
    expect(screen.getByRole("alert")).toHaveTextContent("non-empty password");
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it("submits valid input, displays results, clears input, and avoids browser storage", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch").mockResolvedValueOnce({
      ok: true,
      json: async () => MOCK_SUCCESS_RESPONSE,
    });

    render(<App />);
    const input = screen.getByLabelText("Enter password to analyze");
    fireEvent.change(input, { target: { value: "SyntheticStrong!99" } });
    fireEvent.click(screen.getByRole("button", { name: "Analyze Password" }));

    await waitFor(() => {
      expect(screen.getByText("86")).toBeInTheDocument();
    });

    expect(fetchSpy).toHaveBeenCalledWith(
      "http://127.0.0.1:8000/api/v1/analyze",
      expect.objectContaining({
        method: "POST",
        body: JSON.stringify({ password: "SyntheticStrong!99" }),
      })
    );
    expect(screen.getByText("VERY STRONG")).toBeInTheDocument();
    expect(screen.getByText("37.21")).toBeInTheDocument();
    expect(screen.getByText("Not Performed")).toBeInTheDocument();
    expect(screen.getByText("LOW")).toBeInTheDocument();
    expect(input).toHaveValue("");
    expect(localStorage.length).toBe(0);
    expect(sessionStorage.length).toBe(0);
  });

  it("displays safe error on backend/network failure", async () => {
    vi.spyOn(globalThis, "fetch").mockRejectedValueOnce(new Error("ECONNREFUSED"));
    render(<App />);
    const input = screen.getByLabelText("Enter password to analyze");
    fireEvent.change(input, { target: { value: "SyntheticTest!1" } });
    fireEvent.click(screen.getByRole("button", { name: "Analyze Password" }));

    await waitFor(() => {
      expect(screen.getByRole("alert")).toHaveTextContent(
        "Unable to reach the local PasswordGuard backend"
      );
    });
  });

  it("prevents duplicate submissions while loading", async () => {
    let resolveFetch;
    const fetchSpy = vi.spyOn(globalThis, "fetch").mockImplementationOnce(
      () =>
        new Promise((resolve) => {
          resolveFetch = resolve;
        })
    );

    render(<App />);
    const input = screen.getByLabelText("Enter password to analyze");
    fireEvent.change(input, { target: { value: "SyntheticTest!1" } });
    const submitBtn = screen.getByRole("button", { name: "Analyze Password" });
    fireEvent.click(submitBtn);

    expect(screen.getByRole("button", { name: "Analyzing..." })).toBeDisabled();
    fireEvent.click(screen.getByRole("button", { name: "Analyzing..." }));
    expect(fetchSpy).toHaveBeenCalledTimes(1);

    resolveFetch({ ok: true, json: async () => MOCK_SUCCESS_RESPONSE });
    await waitFor(() => expect(screen.getByText("86")).toBeInTheDocument());
  });

  it("handles scoring_limited warning and unavailable estimate", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValueOnce({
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
});
