import { describe, expect, it } from "vitest";
import { cloudinaryUrl } from "../cloudinary";

const UPLOAD = "https://res.cloudinary.com/demo/image/upload";
const TRANSFORM = "f_auto,q_auto,c_limit,w_800";

describe("cloudinaryUrl", () => {
  it("inserts the transform into a plain upload URL", () => {
    expect(cloudinaryUrl(`${UPLOAD}/sample.jpg`, 800)).toBe(
      `${UPLOAD}/${TRANSFORM}/sample.jpg`,
    );
  });

  it("keeps the version segment after the inserted transform", () => {
    expect(cloudinaryUrl(`${UPLOAD}/v1712345678/sample.jpg`, 800)).toBe(
      `${UPLOAD}/${TRANSFORM}/v1712345678/sample.jpg`,
    );
  });

  it("does not stack on an existing w_400 transform", () => {
    expect(cloudinaryUrl(`${UPLOAD}/w_400/sample.jpg`, 800)).toBe(
      `${UPLOAD}/w_400/sample.jpg`,
    );
  });

  it("does not stack on an existing f_auto,q_auto transform", () => {
    expect(cloudinaryUrl(`${UPLOAD}/f_auto,q_auto/sample.jpg`, 800)).toBe(
      `${UPLOAD}/f_auto,q_auto/sample.jpg`,
    );
  });

  it("leaves signed URLs untouched", () => {
    expect(cloudinaryUrl(`${UPLOAD}/s--SIG--/sample.jpg`, 800)).toBe(
      `${UPLOAD}/s--SIG--/sample.jpg`,
    );
  });

  it("leaves non-Cloudinary URLs untouched", () => {
    expect(cloudinaryUrl("https://example.com/photos/obra.jpg", 800)).toBe(
      "https://example.com/photos/obra.jpg",
    );
  });

  it("keeps a folder public id", () => {
    expect(cloudinaryUrl(`${UPLOAD}/bienal_2024/foo.jpg`, 800)).toBe(
      `${UPLOAD}/${TRANSFORM}/bienal_2024/foo.jpg`,
    );
  });

  it("leaves an empty string untouched", () => {
    expect(cloudinaryUrl("", 800)).toBe("");
  });
});
