/**
 * Inserts Cloudinary delivery transformations (f_auto, q_auto, width) into an
 * uploaded image URL. URLs that are not Cloudinary uploads are returned as-is.
 */
export function cloudinaryUrl(url: string, width: number): string {
  if (!url || !url.includes("/image/upload/")) return url;

  const rest = url.slice(url.indexOf("/image/upload/") + "/image/upload/".length);
  // A transform segment already present looks like "w_400/..." or "f_auto,q_auto/...".
  if (/^[a-z]+_[^/]+/.test(rest)) return url;

  return url.replace(
    "/image/upload/",
    `/image/upload/f_auto,q_auto,w_${width}/`,
  );
}
