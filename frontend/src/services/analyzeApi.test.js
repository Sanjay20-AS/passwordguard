import { beforeEach, describe, expect, it, vi } from "vitest";
import { analyzePassword } from "./analyzeApi";

describe("analyzeApi local-only URL validation and error handling", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it("accepts a valid localhost API URL", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch").mockResolvedValueOnce({
      ok: true,
      json: async () => ({ score: 80 }),
    });

    const data = await analyzePassword("SyntheticTest!99", "http://localhost:8000");
    expect(data).toEqual({ score: 80 });
    expect(fetchSpy).toHaveBeenCalledWith(
      "http://localhost:8000/api/v1/analyze",
      expect.objectContaining({ method: "POST" })
    );
  });

  it("accepts a valid 127.0.0.1 API URL", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch").mockResolvedValueOnce({
      ok: true,
      json: async () => ({ score: 80 }),
    });

    const data = await analyzePassword("SyntheticTest!99", "http://127.0.0.1:8000");
    expect(data).toEqual({ score: 80 });
    expect(fetchSpy).toHaveBeenCalledWith(
      "http://127.0.0.1:8000/api/v1/analyze",
      expect.objectContaining({ method: "POST" })
    );
  });

  it("rejects remote hostnames before calling fetch", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    await expect(
      analyzePassword("SyntheticTest!99", "http://example.com:8000")
    ).rejects.toThrow("PasswordGuard only permits a local HTTP backend");
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it("rejects non-loopback IP addresses before calling fetch", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    await expect(
      analyzePassword("SyntheticTest!99", "http://192.168.1.10:8000")
    ).rejects.toThrow("PasswordGuard only permits a local HTTP backend");
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it("rejects unsupported protocols before calling fetch", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    await expect(
      analyzePassword("SyntheticTest!99", "https://127.0.0.1:8000")
    ).rejects.toThrow("PasswordGuard only permits a local HTTP backend");
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it("rejects malformed URLs, credentials, query strings, and fragments before calling fetch", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    for (const badUrl of [
      "not-a-url",
      "http://user:pass@localhost:8000",
      "http://localhost:8000?token=1",
      "http://localhost:8000#frag",
    ]) {
      await expect(
        analyzePassword("SyntheticTest!99", badUrl)
      ).rejects.toThrow("PasswordGuard only permits a local HTTP backend");
    }
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it("maps HTTP 413 to a safe static error", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValueOnce({
      ok: false,
      status: 413,
    });
    await expect(
      analyzePassword("SyntheticTest!99", "http://127.0.0.1:8000")
    ).rejects.toThrow("The submitted input exceeds the maximum allowed size.");
  });

  it("maps HTTP 422 to a safe static error", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValueOnce({
      ok: false,
      status: 422,
    });
    await expect(
      analyzePassword("SyntheticTest!99", "http://127.0.0.1:8000")
    ).rejects.toThrow("Please enter a valid non-empty password (max 256 characters).");
  });
});
