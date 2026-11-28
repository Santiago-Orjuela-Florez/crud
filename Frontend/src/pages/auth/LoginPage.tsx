import React, { useState } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import { AlertBanner } from "../../components/common/AlertBanner";
import { useAuth } from "../../hooks/useAuth";
import { getErrorMessage } from "../../utils/formatters";

interface DemoAccount {
  label: string;
  icon: string;
  email: string;
  password: string;
}

const DEMO_ACCOUNTS: DemoAccount[] = [
  {
    label: "Admin",
    icon: "admin_panel_settings",
    email: "admin@sistema.com",
    password: "Admin1234!",
  },
  {
    label: "Coordinador",
    icon: "manage_accounts",
    email: "coordinador@sistema.com",
    password: "Coord1234!",
  },
  {
    label: "Profesor",
    icon: "cast_for_education",
    email: "profesor@sistema.com",
    password: "Profe1234!",
  },
  {
    label: "Estudiante",
    icon: "school",
    email: "estudiante@sistema.com",
    password: "Estud1234!",
  },
];

export function LoginPage() {
  const { isAuthenticated, login } = useAuth();
  const navigate = useNavigate();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [remember, setRemember] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  if (isAuthenticated) {
    return <Navigate to="/courses" replace />;
  }

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      await login({ email: email.trim(), password }, remember);
      navigate("/courses", { replace: true });
    } catch (err) {
      setError(getErrorMessage(err, "No fue posible iniciar sesión"));
    } finally {
      setSubmitting(false);
    }
  };

  const fillDemoAccount = (account: DemoAccount) => {
    setEmail(account.email);
    setPassword(account.password);
    setError(null);
  };

  return (
    <div className="login-screen">
      <div className="login-card">
        <div className="login-brand">
          <div className="brand-mark">
            <span className="material-symbols-outlined">school</span>
          </div>
          <h1>Iniciar sesión</h1>
          <p>Accede a AulaGest para administrar cursos, usuarios e inscripciones.</p>
        </div>

        {error && (
          <AlertBanner
            variant="error"
            message={error}
            onClose={() => setError(null)}
          />
        )}

        <form className="login-form" onSubmit={handleSubmit}>
          <div className="form-field">
            <label className="form-label" htmlFor="login-email">
              Correo institucional
            </label>
            <div className="input-with-icon">
              <span className="material-symbols-outlined input-leading">mail</span>
              <input
                id="login-email"
                type="email"
                className="input"
                placeholder="admin@sistema.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                autoComplete="email"
              />
            </div>
          </div>

          <div className="form-field">
            <label className="form-label" htmlFor="login-password">
              Contraseña
            </label>
            <div className="input-with-icon">
              <span className="material-symbols-outlined input-leading">lock</span>
              <input
                id="login-password"
                type={showPassword ? "text" : "password"}
                className="input"
                placeholder="Ingresa tu contraseña"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                autoComplete="current-password"
              />
              <button
                type="button"
                className="input-trailing-btn"
                onClick={() => setShowPassword((prev) => !prev)}
                aria-label={showPassword ? "Ocultar contraseña" : "Mostrar contraseña"}
              >
                <span className="material-symbols-outlined">
                  {showPassword ? "visibility_off" : "visibility"}
                </span>
              </button>
            </div>
          </div>

          <label className="checkbox-row">
            <input
              type="checkbox"
              checked={remember}
              onChange={(e) => setRemember(e.target.checked)}
            />
            <span>Mantener sesión iniciada en este equipo</span>
          </label>

          <button type="submit" className="btn btn-primary" disabled={submitting}>
            <span className="material-symbols-outlined">login</span>
            <span>{submitting ? "Ingresando..." : "Iniciar sesión"}</span>
          </button>
        </form>

        <div className="login-hint">
          <span>Accesos de prueba por rol (clic para autocompletar):</span>
          <div className="demo-accounts-grid">
            {DEMO_ACCOUNTS.map((acc) => (
              <button
                key={acc.email}
                type="button"
                className="demo-account-btn"
                onClick={() => fillDemoAccount(acc)}
              >
                <span className="material-symbols-outlined">{acc.icon}</span>
                <span>{acc.label}</span>
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
