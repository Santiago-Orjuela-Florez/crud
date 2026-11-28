import React, { useCallback, useEffect, useMemo, useState } from "react";
import { AlertBanner, AlertVariant } from "../../components/common/AlertBanner";
import { Badge, getRoleTone } from "../../components/common/Badge";
import { useAuth } from "../../hooks/useAuth";
import { catalogService } from "../../services/catalogService";
import { courseService } from "../../services/courseService";
import { enrollmentService } from "../../services/enrollmentService";
import { userService } from "../../services/userService";
import { Course, Enrollment, InscriptionStatus, Role, User } from "../../types";
import { getErrorMessage } from "../../utils/formatters";
import {
  canDeleteUsers,
  canManageAdminUsers,
  normalizeRole,
} from "../../utils/roles";

interface FeedbackState {
  variant: AlertVariant;
  message: string;
}

export function UsersPage() {
  const { user: currentUser } = useAuth();
  const currentRole = normalizeRole(currentUser?.role?.name);
  const allowDelete = canDeleteUsers(currentRole);
  const allowAdminRole = canManageAdminUsers(currentRole);

  const [users, setUsers] = useState<User[]>([]);
  const [roles, setRoles] = useState<Role[]>([]);
  const [courses, setCourses] = useState<Course[]>([]);
  const [statuses, setStatuses] = useState<InscriptionStatus[]>([]);
  const [enrollments, setEnrollments] = useState<Enrollment[]>([]);
  const [loading, setLoading] = useState(true);

  const [editingId, setEditingId] = useState<number | null>(null);
  const [firstName, setFirstName] = useState("");
  const [lastName, setLastName] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [roleId, setRoleId] = useState<string>("");
  const [password, setPassword] = useState("");
  const [selectedCourseId, setSelectedCourseId] = useState<string>("");
  const [saving, setSaving] = useState(false);

  const [search, setSearch] = useState("");
  const [filterRole, setFilterRole] = useState<string>("");
  const [feedback, setFeedback] = useState<FeedbackState | null>(null);

  const assignableRoles = useMemo(
    () =>
      allowAdminRole
        ? roles
        : roles.filter((r) => r.name.toUpperCase() !== "ADMIN"),
    [roles, allowAdminRole]
  );

  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const [usersData, rolesData, coursesData, statusesData, enrollmentsData] =
        await Promise.all([
          userService.getAll(),
          catalogService.getRoles(),
          courseService.getAll(),
          catalogService.getInscriptionStatuses(),
          enrollmentService.getAll(),
        ]);
      setUsers(usersData);
      setRoles(rolesData);
      setCourses(coursesData);
      setStatuses(statusesData);
      setEnrollments(enrollmentsData);

      const allowedRoles = allowAdminRole
        ? rolesData
        : rolesData.filter((r) => r.name.toUpperCase() !== "ADMIN");
      if (allowedRoles.length > 0) {
        const studentRole =
          allowedRoles.find((r) => r.name.toUpperCase() === "ESTUDIANTE") ??
          allowedRoles[0];
        setRoleId((prev) => prev || String(studentRole.id));
      }
    } catch (err) {
      setFeedback({
        variant: "error",
        message: getErrorMessage(err, "No fue posible cargar los usuarios"),
      });
    } finally {
      setLoading(false);
    }
  }, [allowAdminRole]);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  const roleMap = useMemo(() => {
    const map = new Map<number, Role>();
    roles.forEach((r) => map.set(r.id, r));
    return map;
  }, [roles]);

  const courseMap = useMemo(() => {
    const map = new Map<number, Course>();
    courses.forEach((c) => map.set(c.id, c));
    return map;
  }, [courses]);

  const coursesByUser = useMemo(() => {
    const map = new Map<number, string[]>();
    enrollments.forEach((e) => {
      const courseName = courseMap.get(e.course_id)?.name ?? `Curso #${e.course_id}`;
      const current = map.get(e.user_id) ?? [];
      current.push(courseName);
      map.set(e.user_id, current);
    });
    return map;
  }, [enrollments, courseMap]);

  const filteredUsers = useMemo(() => {
    const term = search.trim().toLowerCase();
    return users.filter((u) => {
      const matchesRole = !filterRole || u.role_id === Number(filterRole);
      const fullName = `${u.first_name} ${u.last_name}`.toLowerCase();
      const matchesSearch =
        !term ||
        fullName.includes(term) ||
        u.email.toLowerCase().includes(term) ||
        String(u.id).includes(term);
      return matchesRole && matchesSearch;
    });
  }, [users, search, filterRole]);

  const resetForm = () => {
    setEditingId(null);
    setFirstName("");
    setLastName("");
    setEmail("");
    setPhone("");
    setPassword("");
    setSelectedCourseId("");
    const studentRole =
      assignableRoles.find((r) => r.name.toUpperCase() === "ESTUDIANTE") ??
      assignableRoles[0];
    setRoleId(studentRole ? String(studentRole.id) : "");
  };

  const handleEdit = (targetUser: User) => {
    setEditingId(targetUser.id);
    setFirstName(targetUser.first_name);
    setLastName(targetUser.last_name);
    setEmail(targetUser.email);
    setPhone(targetUser.phone ?? "");
    setRoleId(String(targetUser.role_id));
    setPassword("");
    setSelectedCourseId("");
    setFeedback(null);
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setFeedback(null);
    setSaving(true);

    try {
      if (editingId !== null) {
        await userService.update(editingId, {
          first_name: firstName.trim(),
          last_name: lastName.trim(),
          email: email.trim(),
          phone: phone.trim() || null,
          role_id: Number(roleId),
        });
        setFeedback({
          variant: "success",
          message: "Usuario actualizado correctamente.",
        });
      } else {
        const createdUser = await userService.create({
          first_name: firstName.trim(),
          last_name: lastName.trim(),
          email: email.trim(),
          phone: phone.trim() || null,
          role_id: Number(roleId),
          password,
        });

        if (selectedCourseId) {
          const initialStatus =
            statuses.find((s) => s.name.toUpperCase() === "INSCRITO") ??
            statuses[0];

          if (initialStatus) {
            try {
              await enrollmentService.create({
                user_id: createdUser.id,
                course_id: Number(selectedCourseId),
                inscription_status_id: initialStatus.id,
              });
              const chosenCourse = courseMap.get(Number(selectedCourseId));
              setFeedback({
                variant: "success",
                message: `Usuario creado y matriculado en "${chosenCourse?.name ?? "el curso seleccionado"}".`,
              });
            } catch (enrollErr) {
              setFeedback({
                variant: "warning",
                message: `Usuario creado, pero no se pudo matricular en el curso: ${getErrorMessage(enrollErr)}`,
              });
            }
          } else {
            setFeedback({
              variant: "warning",
              message:
                "Usuario creado, pero no hay estados de inscripción configurados para matricularlo.",
            });
          }
        } else {
          setFeedback({
            variant: "success",
            message: "Usuario creado correctamente.",
          });
        }
      }

      resetForm();
      await loadData();
    } catch (err) {
      setFeedback({
        variant: "error",
        message: getErrorMessage(err, "No fue posible guardar el usuario"),
      });
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (targetUser: User) => {
    const confirmed = window.confirm(
      `¿Deseas eliminar a ${targetUser.first_name} ${targetUser.last_name}?`
    );
    if (!confirmed) return;

    setFeedback(null);
    try {
      await userService.remove(targetUser.id);
      if (editingId === targetUser.id) resetForm();
      setFeedback({
        variant: "success",
        message: "Usuario eliminado correctamente.",
      });
      await loadData();
    } catch (err) {
      setFeedback({
        variant: "error",
        message: getErrorMessage(
          err,
          "No se pudo eliminar el usuario (verifica si tiene matrículas asociadas)"
        ),
      });
    }
  };

  return (
    <>
      <header className="page-header">
        <div>
          <h1 className="page-title">Gestión de usuarios</h1>
          <p className="page-subtitle">
            {allowAdminRole
              ? "Administra todos los roles, registra usuarios y matricúlalos directamente en un curso."
              : "Registra y edita coordinadores, profesores y estudiantes con matrícula directa a cursos."}
          </p>
        </div>
        <div className="stat-strip">
          <div className="stat-chip">
            <span className="material-symbols-outlined">group</span>
            <span>Usuarios:</span>
            <strong>{users.length}</strong>
          </div>
        </div>
      </header>

      {feedback && (
        <AlertBanner
          variant={feedback.variant}
          message={feedback.message}
          onClose={() => setFeedback(null)}
        />
      )}

      <section className="card">
        <div className="card-header">
          <h2 className="card-title">
            <span className="material-symbols-outlined">
              {editingId ? "edit" : "person_add"}
            </span>
            <span>{editingId ? `Editar usuario #${editingId}` : "Crear usuario"}</span>
          </h2>
        </div>

        <form className="card-body" onSubmit={handleSubmit}>
          <div className="form-grid">
            <div className="form-field">
              <label className="form-label" htmlFor="user-first-name">
                Nombre
              </label>
              <input
                id="user-first-name"
                type="text"
                className="input"
                placeholder="Ej. María"
                value={firstName}
                onChange={(e) => setFirstName(e.target.value)}
                required
                maxLength={255}
              />
            </div>

            <div className="form-field">
              <label className="form-label" htmlFor="user-last-name">
                Apellido
              </label>
              <input
                id="user-last-name"
                type="text"
                className="input"
                placeholder="Ej. Gómez"
                value={lastName}
                onChange={(e) => setLastName(e.target.value)}
                required
                maxLength={255}
              />
            </div>

            <div className="form-field">
              <label className="form-label" htmlFor="user-email">
                Correo institucional
              </label>
              <input
                id="user-email"
                type="email"
                className="input"
                placeholder="maria.gomez@aulagest.edu"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>

            <div className="form-field">
              <label className="form-label" htmlFor="user-phone">
                Teléfono (opcional)
              </label>
              <input
                id="user-phone"
                type="text"
                className="input"
                placeholder="Ej. 3001234567"
                value={phone}
                onChange={(e) => setPhone(e.target.value)}
                maxLength={50}
              />
            </div>

            <div className="form-field">
              <label className="form-label" htmlFor="user-role">
                Rol
              </label>
              <select
                id="user-role"
                className="select"
                value={roleId}
                onChange={(e) => setRoleId(e.target.value)}
                required
              >
                <option value="" disabled>
                  Selecciona un rol
                </option>
                {assignableRoles.map((r) => (
                  <option key={r.id} value={r.id}>
                    {r.name}
                  </option>
                ))}
              </select>
            </div>

            {editingId === null && (
              <>
                <div className="form-field">
                  <label className="form-label" htmlFor="user-password">
                    Contraseña
                  </label>
                  <input
                    id="user-password"
                    type="password"
                    className="input"
                    placeholder="Mínimo 8 caracteres"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    required
                    minLength={8}
                    maxLength={255}
                  />
                </div>

                <div className="form-field">
                  <label className="form-label" htmlFor="user-course">
                    Curso a matricular (opcional)
                  </label>
                  <select
                    id="user-course"
                    className="select"
                    value={selectedCourseId}
                    onChange={(e) => setSelectedCourseId(e.target.value)}
                  >
                    <option value="">Sin matrícula inicial</option>
                    {courses.map((c) => {
                      const remaining = Math.max(c.quota - (c.enrolled_count ?? 0), 0);
                      return (
                        <option key={c.id} value={c.id} disabled={remaining === 0}>
                          {c.name} ({remaining > 0 ? `${remaining} cupos` : "Sin cupos"})
                        </option>
                      );
                    })}
                  </select>
                  <span className="form-hint">
                    Si eliges un curso, el usuario quedará inscrito automáticamente.
                  </span>
                </div>
              </>
            )}
          </div>

          <div className="form-actions">
            {editingId !== null && (
              <button type="button" className="btn btn-secondary" onClick={resetForm}>
                Cancelar edición
              </button>
            )}
            <button type="submit" className="btn btn-primary" disabled={saving}>
              <span className="material-symbols-outlined">
                {editingId ? "save" : "person_add"}
              </span>
              <span>
                {saving
                  ? "Guardando..."
                  : editingId
                  ? "Actualizar usuario"
                  : "Crear usuario"}
              </span>
            </button>
          </div>
        </form>
      </section>

      <section className="card">
        <div className="card-header">
          <h2 className="card-title">
            <span className="material-symbols-outlined">badge</span>
            <span>Usuarios registrados</span>
          </h2>
          <span className="mono">{filteredUsers.length} registros</span>
        </div>

        <div className="table-toolbar">
          <div className="toolbar-filters">
            <div className="input-with-icon search-box">
              <span className="material-symbols-outlined input-leading">search</span>
              <input
                type="text"
                className="input"
                placeholder="Buscar por nombre, correo o ID..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
            </div>

            <select
              className="select filter-select"
              value={filterRole}
              onChange={(e) => setFilterRole(e.target.value)}
              aria-label="Filtrar por rol"
            >
              <option value="">Todos los roles</option>
              {roles.map((r) => (
                <option key={r.id} value={r.id}>
                  {r.name}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="table-wrapper">
          {loading ? (
            <div className="empty-state">
              <span className="material-symbols-outlined">progress_activity</span>
              <p>Cargando usuarios...</p>
            </div>
          ) : filteredUsers.length === 0 ? (
            <div className="empty-state">
              <span className="material-symbols-outlined">person_off</span>
              <p>No se encontraron usuarios con los filtros actuales.</p>
            </div>
          ) : (
            <table className="table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Nombre completo</th>
                  <th>Correo</th>
                  <th>Teléfono</th>
                  <th>Rol</th>
                  <th>Cursos matriculados</th>
                  <th>Acciones</th>
                </tr>
              </thead>
              <tbody>
                {filteredUsers.map((rowUser) => {
                  const roleName =
                    roleMap.get(rowUser.role_id)?.name ?? `Rol #${rowUser.role_id}`;
                  const isTargetAdmin = roleName.toUpperCase() === "ADMIN";
                  const canEditRow = allowAdminRole || !isTargetAdmin;
                  const canDeleteRow =
                    allowDelete && currentUser?.id !== rowUser.id;
                  const userCourses = coursesByUser.get(rowUser.id) ?? [];

                  return (
                    <tr key={rowUser.id}>
                      <td className="mono">#{rowUser.id}</td>
                      <td>
                        <strong>
                          {rowUser.first_name} {rowUser.last_name}
                        </strong>
                      </td>
                      <td>{rowUser.email}</td>
                      <td className="mono">{rowUser.phone || "—"}</td>
                      <td>
                        <Badge label={roleName} tone={getRoleTone(roleName)} />
                      </td>
                      <td>
                        {userCourses.length === 0 ? (
                          <span className="form-hint">Sin cursos</span>
                        ) : (
                          userCourses.join(", ")
                        )}
                      </td>
                      <td>
                        <div className="actions-cell">
                          {canEditRow ? (
                            <button
                              type="button"
                              className="btn-icon"
                              title="Editar usuario"
                              onClick={() => handleEdit(rowUser)}
                            >
                              <span className="material-symbols-outlined">edit</span>
                            </button>
                          ) : (
                            <span className="form-hint">Protegido</span>
                          )}
                          {canDeleteRow && (
                            <button
                              type="button"
                              className="btn-icon danger"
                              title="Eliminar usuario"
                              onClick={() => void handleDelete(rowUser)}
                            >
                              <span className="material-symbols-outlined">delete</span>
                            </button>
                          )}
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          )}
        </div>
      </section>
    </>
  );
}
