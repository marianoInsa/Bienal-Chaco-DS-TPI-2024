import React, { useState, useEffect, useRef, useCallback } from "react";
import { QRCodeSVG } from "qrcode.react";
import { getQRToken } from "./action";

function QRCode({ id }: { id: number }) {
  const [url, setUrl] = useState("");
  const [error, setError] = useState(false);
  const [isFullScreen, setIsFullScreen] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);
  const [containerSize, setContainerSize] = useState(0);
  const [fullscreenSize, setFullscreenSize] = useState(0);

  const getBase = useCallback(() => {
    const envUrl = process.env.NEXT_PUBLIC_APP_URL;
    if (envUrl && envUrl.trim() !== "") {
      return envUrl.replace(/\/+$/, "");
    }
    return window.location.origin.replace(/\/+$/, "");
  }, []);

  const generateUrl = useCallback(async () => {
    if (typeof window === "undefined") return;
    try {
      const token = (await getQRToken(id)).qr_token;
      const base = getBase();
      const newUrl = `${base}/Esculturas/${id}/${encodeURIComponent(token)}`;
      setUrl(newUrl);
      setError(false);
    } catch (err) {
      console.error("Error generating QR URL:", err);
      setUrl("");
      setError(true);
    }
  }, [id, getBase]);

  const computeSizes = useCallback(() => {
    if (containerRef.current) {
      const w = containerRef.current.clientWidth;
      setContainerSize(Math.min(400, Math.max(0, w - 32)));
    }
    setFullscreenSize(
      Math.floor(Math.min(window.innerWidth, window.innerHeight) * 0.9)
    );
  }, []);

  useEffect(() => {
    computeSizes();
    const onResize = () => computeSizes();
    window.addEventListener("resize", onResize);
    window.addEventListener("orientationchange", onResize);
    return () => {
      window.removeEventListener("resize", onResize);
      window.removeEventListener("orientationchange", onResize);
    };
  }, [computeSizes]);

  useEffect(() => {
    let isMounted = true;
    const run = async () => {
      if (!isMounted) return;
      await generateUrl();
    };
    run();
    const interval = setInterval(run, 50000);
    return () => {
      isMounted = false;
      clearInterval(interval);
    };
  }, [generateUrl]);

  useEffect(() => {
    if (!isFullScreen) return;
    const prev = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setIsFullScreen(false);
    };
    document.addEventListener("keydown", onKey);
    return () => {
      document.body.style.overflow = prev;
      document.removeEventListener("keydown", onKey);
    };
  }, [isFullScreen]);

  return (
    <div ref={containerRef} id="qr" style={{ width: "100%" }}>
      {isFullScreen ? (
        <div
          role="dialog"
          aria-modal="true"
          aria-label="Código QR en pantalla completa"
          className="fixed inset-0 bg-white flex flex-col items-center justify-center p-4"
          style={{ zIndex: 9999 }}
        >
          <button
            type="button"
            onClick={() => setIsFullScreen(false)}
            aria-label="Cerrar pantalla completa"
            className="absolute top-4 right-4 text-gray-700 hover:text-black text-2xl font-bold"
          >
            ✕
          </button>
          {error && (
            <p role="alert" className="text-red-600 text-sm text-center my-2">
              Error al generar el código QR. Se reintentará automáticamente.
            </p>
          )}
          {url && !error && fullscreenSize > 0 && (
            <QRCodeSVG
              value={url}
              size={fullscreenSize}
              marginSize={4}
              bgColor="#FFFFFF"
              fgColor="#000000"
              role="img"
              aria-label={`Código QR para votar obra ${id}`}
            />
          )}
          <p className="text-xs text-gray-500 mt-2">
            El código se renueva automáticamente.
          </p>
        </div>
      ) : (
        <>
          {error && (
            <p role="alert" className="text-red-600 text-sm text-center my-2">
              Error al generar el código QR. Se reintentará automáticamente.
            </p>
          )}
          {url && !error && containerSize > 0 && (
            <div style={{ display: "flex", justifyContent: "center" }}>
              <QRCodeSVG
                value={url}
                size={containerSize}
                marginSize={4}
                bgColor="#FFFFFF"
                fgColor="#000000"
                onClick={() => setIsFullScreen(true)}
                role="img"
                aria-label={`Código QR para votar obra ${id}`}
                style={{ cursor: "pointer" }}
              />
            </div>
          )}
          {url && !error && (
            <>
              <div className="flex items-center justify-center gap-3 mt-2">
                <button
                  type="button"
                  onClick={() => setIsFullScreen(true)}
                  className="text-sm text-blue-600 underline hover:text-blue-800"
                  aria-label="Ampliar QR"
                >
                  Ampliar
                </button>
              </div>
              <p className="text-xs text-gray-500 text-center mt-1">
                El código se renueva automáticamente.
              </p>
            </>
          )}
        </>
      )}
    </div>
  );
}

export default QRCode;
