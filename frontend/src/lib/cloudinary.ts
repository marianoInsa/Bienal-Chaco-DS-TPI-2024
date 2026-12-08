/**
 * Inserts Cloudinary delivery transformations (f_auto, q_auto, c_limit, width)
 * into an uploaded image URL. URLs that are not unsigned Cloudinary uploads are
 * returned unchanged.
 */
const TRANSFORM_KEY =
  /^(?:a|ar|b|c|co|dpr|e|f|fl|g|h|if|l|o|q|r|t|u|w|x|y|z)_/;

export function cloudinaryUrl(url: string, width: number): string {
  const marker = "/image/upload/";
  if (!url || !url.includes(marker)) return url;

  const rest = url.slice(url.indexOf(marker) + marker.length);

  // Signed uploads already carry their signature; inserting a transform breaks them.
  if (rest.startsWith("s--")) return url;

  // Only the first path segment can be a transformation; a public id is never one.
  if (TRANSFORM_KEY.test(rest.split("/")[0])) return url;

  return url.replace(
    marker,
    `/image/upload/f_auto,q_auto,c_limit,w_${width}/`,
  );
}
