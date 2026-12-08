"use client";
import Link from "next/link";
import { useFormState, useFormStatus } from "react-dom";
import { useState } from "react";
import { handleRegister } from "./actions";

function SubmitButton({
  disabled,
}: {
  disabled: boolean;
}) {
  const { pending } = useFormStatus();
  return (
    <button
      disabled={pending || disabled}
      type="submit"
      className="disabled:bg-gray-400 bg-blue-600 text-white p-2 rounded"
    >
      {pending ? "Registrando…" : "Registrarse"}
    </button>
  );
}

export default function RegisterForm({ next }: { next: string }) {
  const [state, formAction] = useFormState(handleRegister, { error: "" });
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [passwordsMatch, setPasswordsMatch] = useState<boolean | null>(null);

  const handlePasswordChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const newPassword = e.target.value;
    setPassword(newPassword);
    if (confirmPassword) {
      setPasswordsMatch(confirmPassword === newPassword);
    }
  };

  const handleConfirmPasswordChange = (
    e: React.ChangeEvent<HTMLInputElement>,
  ) => {
    const confirmValue = e.target.value;
    setConfirmPassword(confirmValue);
    setPasswordsMatch(password === confirmValue);
  };

  const getBorderColor = (field: "password" | "confirm") => {
    if (field === "password" && passwordsMatch !== null) {
      return passwordsMatch ? "border-green-500" : "border-red-500";
    }
    if (field === "confirm" && confirmPassword) {
      return passwordsMatch ? "border-green-500" : "border-red-500";
    }
    return "border-gray-300";
  };

  return (
    <div className="mx-auto flex p-5 flex-col justify-center items-center">
      <div className="p-10 border drop-shadow-md shadow-sm w-96 rounded-xl">
        <h1 className="font-bold text-xl mb-4">Registrarse</h1>
        <form className="flex flex-col space-y-4" action={formAction}>
          <input type="hidden" name="next" value={next} />
          <input
            type="text"
            placeholder="Nombre"
            name="nombre"
            autoComplete="given-name"
            className="border p-2 rounded"
            required
          />
          <input
            type="text"
            placeholder="Apellido"
            name="apellido"
            autoComplete="family-name"
            className="border p-2 rounded"
            required
          />
          <input
            type="email"
            placeholder="Email"
            name="correo"
            autoComplete="email"
            className="border p-2 rounded"
            required
          />
          <input
            type="password"
            placeholder="Contraseña"
            name="contrasenia_hasheada"
            autoComplete="new-password"
            minLength={8}
            className={`border p-2 rounded transition-colors ${getBorderColor("password")}`}
            value={password}
            onChange={handlePasswordChange}
            required
          />
          <input
            type="password"
            placeholder="Confirmar contraseña"
            autoComplete="new-password"
            minLength={8}
            className={`border p-2 rounded transition-colors ${getBorderColor("confirm")}`}
            value={confirmPassword}
            onChange={handleConfirmPasswordChange}
            required
          />
          {passwordsMatch === false && (
            <p className="text-red-600 text-sm">
              Las contraseñas no coinciden
            </p>
          )}
          <SubmitButton disabled={passwordsMatch === false} />
          {state?.error && (
            <p role="alert" className="text-red-600 text-sm">
              {state.error}
            </p>
          )}
        </form>
        <Link
          href={
            next
              ? `/login?next=${encodeURIComponent(next)}`
              : "/login"
          }
          className="mt-4 text-blue-600 underline block"
        >
          Volver a Login
        </Link>
      </div>
    </div>
  );
}
