import React from "react";

export type BadgeTone =
  | "primary"
  | "secondary"
  | "tertiary"
  | "success"
  | "warning"
  | "error";

interface BadgeProps {
  label: string;
  tone?: BadgeTone;
  dot?: boolean;
}

export function Badge({ label, tone = "secondary", dot = false }: BadgeProps) {
  return (
    <span className={`badge badge-${tone}`}>
      {dot && <span className="badge-dot" />}
      {label}
    </span>
  );
}

export function getRoleTone(roleName: string): BadgeTone {
  const upper = roleName.toUpperCase();
  if (upper.includes("ADMIN")) return "primary";
  if (upper.includes("COORDINADOR")) return "secondary";
  if (upper.includes("PROFESOR") || upper.includes("DOCENTE")) return "tertiary";
  return "success";
}

export function getModalityTone(modalityName: string): BadgeTone {
  const upper = modalityName.toUpperCase();
  if (upper.includes("VIRTUAL")) return "primary";
  if (upper.includes("REMOTO")) return "tertiary";
  return "secondary";
}

export function getStatusTone(statusName: string): BadgeTone {
  const upper = statusName.toUpperCase();
  if (upper.includes("APROBADO") || upper.includes("CERTIFICADO")) return "success";
  if (upper.includes("RECHAZADO")) return "error";
  if (upper.includes("INSCRITO")) return "primary";
  return "secondary";
}
