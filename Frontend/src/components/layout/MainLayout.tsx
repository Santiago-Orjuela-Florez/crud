import React from "react";
import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../../hooks/useAuth";
import {
  canAccessReports,
  canAccessUsers,
  isStudentRole,
  isTeacherRole,
  normalizeRole,
} from "../../utils/roles";
import { Badge, getRoleTone } from "../common/Badge";

export function MainLayout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const role = normalizeRole(user?.role?.name);
  const showUsers = canAccessUsers(role);
  const showReports = canAccessReports(role);
  const isTeacher = isTeacherRole(role);
  const isStudent = isStudentRole(role);

  const coursesLabel = isTeacher
    ? "Mis cursos"
    : isStudent
    ? "Catálogo de cursos"
    : "Cursos";

  const enrollmentsLabel = isTeacher
    ? "Estudiantes inscritos"
    : isStudent
    ? "Mis inscripciones"
    : "Inscripciones";

  const handleLogout = async () => {
    await logout();
    navigate("/login", { replace: true });
  };

  const initials = user
    ? `${user.first_name[0] ?? ""}${user.last_name[0] ?? ""}`.toUpperCase()
    : "AG";

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">
            <span className="material-symbols-outlined">school</span>
          </div>
          <div>
            <div className="brand-title">AulaGest</div>
            <div className="brand-subtitle">
              {isStudent
                ? "Portal estudiantil"
                : isTeacher
                ? "Panel docente"
                : role === "COORDINADOR"
                ? "Coordinación académica"
                : "Administración"}
            </div>
          </div>
        </div>

        <div className="nav-section-label">Navegación</div>
        <nav className="nav-list" aria-label="Navegación principal">
          <NavLink
            to="/courses"
            className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}
          >
            <span className="material-symbols-outlined">menu_book</span>
            <span>{coursesLabel}</span>
          </NavLink>

          {showUsers && (
            <NavLink
              to="/users"
              className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}
            >
              <span className="material-symbols-outlined">group</span>
              <span>Usuarios</span>
            </NavLink>
          )}

          <NavLink
            to="/enrollments"
            className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}
          >
            <span className="material-symbols-outlined">how_to_reg</span>
            <span>{enrollmentsLabel}</span>
          </NavLink>

          {showReports && (
            <NavLink
              to="/reports"
              className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}
            >
              <span className="material-symbols-outlined">analytics</span>
              <span>Reportes SQL</span>
            </NavLink>
          )}
        </nav>

        <div className="sidebar-footer">
          {user && (
            <div className="user-pill">
              <div className="user-avatar">{initials}</div>
              <div className="user-pill-info">
                <div className="user-pill-name">
                  {user.first_name} {user.last_name}
                </div>
                <div className="user-pill-role">
                  <Badge
                    label={user.role?.name ?? role}
                    tone={getRoleTone(user.role?.name ?? role)}
                  />
                </div>
              </div>
            </div>
          )}

          <button type="button" className="btn btn-secondary" onClick={handleLogout}>
            <span className="material-symbols-outlined">logout</span>
            <span>Cerrar sesión</span>
          </button>
        </div>
      </aside>

      <main className="main-workspace">
        <div className="page-container">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
