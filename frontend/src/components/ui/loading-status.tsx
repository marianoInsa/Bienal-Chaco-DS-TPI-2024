"use client";

import { useEffect, useState } from "react";

export function LoadingStatus({ message }: { message: string }) {
  const [text, setText] = useState("");

  useEffect(() => {
    setText(message);
  }, [message]);

  return (
    <p role="status" aria-live="polite" className="sr-only">
      {text}
    </p>
  );
}
