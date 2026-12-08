"use client";
import Link from "next/link";
import { useFormState, useFormStatus } from "react-dom";
import { handleLogin } from "./actions";

function SubmitButton() {
  const { pending } = useFormStatus();
  return (
    <button
      disabled={pending}
      type="submit"
      className="disabled:bg-gray-400 bg-blue-600 text-white p-2 rounded"
    >
      Iniciar sesión
    </button>
  );
}

export default function LoginForm({ next }: { next: string }) {
  const [state, formAction] = useFormState(handleLogin, { error: "" });

  return (
    <div className="mx-auto flex p-5 flex-col justify-center items-center">
      <div className="p-10 border drop-shadow-md shadow-sm w-96 rounded-xl">
        <h1 className="font-bold text-xl mb-4">Inicio de sesión</h1>
        <form className="flex flex-col space-y-2" action={formAction}>
          <input type="hidden" name="next" value={next} />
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
            autoComplete="current-password"
            className="border p-2 rounded"
            required
          />
          <SubmitButton />
          {state?.error && (
            <p role="alert" className="text-red-600 text-sm">
              {state.error}
            </p>
          )}
        </form>
        <Link
          href={next ? `/register?next=${encodeURIComponent(next)}` : "/register"}
          className="mt-4 text-blue-600 underline"
        >
          Crear una cuenta
        </Link>
      </div>
    </div>
  );
}
