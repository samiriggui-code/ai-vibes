"use client";
import { useFormStatus } from "react-dom";

// Both buttons lock while a signature is on its way: one press, one comment.
export function Envoi({ bloque }: { bloque: boolean }) {
  const { pending } = useFormStatus();
  return (
    <>
      <button className="bouton plein" name="profondeur" value="full" disabled={bloque || pending}>{pending ? "Envoi…" : "J'ai tout lu"}</button>
      <button className="bouton creux" name="profondeur" value="skimmed" disabled={bloque || pending}>J&apos;ai survolé</button>
    </>
  );
}
