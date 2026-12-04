import { afterEach, describe, expect, it } from "vitest";
import { getApiUrl } from "../api";

describe("getApiUrl", () => {
  const originalApiUrl = process.env.API_URL;
  const originalNextPublicApi = process.env.NEXT_PUBLIC_API;

  afterEach(() => {
    process.env.API_URL = originalApiUrl;
    process.env.NEXT_PUBLIC_API = originalNextPublicApi;
  });

  it("prioritizes API_URL over NEXT_PUBLIC_API and strips trailing slashes", () => {
    process.env.API_URL = "http://backend:8000///";
    process.env.NEXT_PUBLIC_API = "http://127.0.0.1:8000";
    expect(getApiUrl()).toBe("http://backend:8000");
  });

  it("falls back to NEXT_PUBLIC_API when API_URL is unset", () => {
    delete process.env.API_URL;
    process.env.NEXT_PUBLIC_API = "http://127.0.0.1:8000/";
    expect(getApiUrl()).toBe("http://127.0.0.1:8000");
  });

  it("returns empty string when neither env var is defined", () => {
    delete process.env.API_URL;
    delete process.env.NEXT_PUBLIC_API;
    expect(getApiUrl()).toBe("");
  });
});
