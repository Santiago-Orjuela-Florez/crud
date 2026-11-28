import React from "react";

export type AlertVariant = "success" | "error" | "warning";

interface AlertBannerProps {
  variant: AlertVariant;
  message: string;
  onClose?: () => void;
}

const iconByVariant: Record<AlertVariant, string> = {
  success: "check_circle",
  error: "error",
  warning: "warning",
};

export function AlertBanner({ variant, message, onClose }: AlertBannerProps) {
  return (
    <div className={`alert alert-${variant}`} role="alert">
      <div className="alert-content">
        <span className="material-symbols-outlined">{iconByVariant[variant]}</span>
        <span>{message}</span>
      </div>
      {onClose && (
        <button
          type="button"
          className="alert-close"
          onClick={onClose}
          aria-label="Cerrar aviso"
        >
          <span className="material-symbols-outlined">close</span>
        </button>
      )}
    </div>
  );
}
