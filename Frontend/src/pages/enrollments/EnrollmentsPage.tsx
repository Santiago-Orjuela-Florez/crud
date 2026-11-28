import React, { useCallback, useEffect, useMemo, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { AlertBanner, AlertVariant } from "../../components/common/AlertBanner";
import { Badge, getStatusTone } from "../../components/common/Badge";
import { useAuth } from "../../hooks/useAuth";
import { catalogService } from "../../services/catalogService";
import { courseService } from "../../services/courseService";
import { enrollmentService } from "../../services/enrollmentService";
import { userService } from "../../services/userService";
import {
  Course,
  Enrollment,
  EnrollmentDetail,
  InscriptionStatus,
  User,
} from "../../types";
import { formatDate, getErrorMessage } from "../../utils/formatters";
import {
  canManageAllEnrollments,
  isStudentRole,
  isTeacherRole,
  normalizeRole,
} from "../../utils/roles";

interface FeedbackState {
  variant: AlertVariant;
  message: string;
}

interface EnrollmentRow {
  id: number;
  user_id: number;
  course_id: number;
  inscription_status_id: number;
  created_at: string;
  studentName: string;
  studentEmail: string;
  courseName: string;
  statusName: string;
}

export function EnrollmentsPage() {
  const { user } = useAuth();
  const [searchParams, setSearchParams] = useSearchParams();

  const role = normalizeRole(user?.role?.name);
  const canManageAll = canManageAllEnrollments(role);
  const isTeacher = isTeacherRole(role);
  const isStudent = isStudentRole(role);

  const [adminEnrollments, setAdminEnrollments] = useState<Enrollment[]>([]);
  const [detailedEnrollments, setDetailedEnrollments] = useState<EnrollmentDetail[]>(
    []
  );
  const [courses, setCourses] = useState<Course[]>([]);
  const [users, setUsers] = useState<User[]>([]);
  const [statuses, setStatuses] = useState<InscriptionStatus[]>([]);
  const [loading, setLoading] = useState(true);

  const [courseId, setCourseId] = useState<string>("");
  const [userId, setUserId] = useState<string>("");
  const [statusId, setStatusId] = useState<string>("");
  const [saving, setSaving] = useState(false);

  const [filterCourse, setFilterCourse] = useState<string>(
    () => searchParams.get("courseId") ?? ""
  );
  const [search, setSearch] = useState("");
  const [feedback, setFeedback] = useState<FeedbackState | null>(null);

  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const statusesData = await catalogService.getInscriptionStatuses();
      setStatuses(statusesData);

      if (statusesData.length > 0) {
        const defaultStatus =
          statusesData.find((s) => s.name.toUpperCase() === "INSCRITO") ??
          statusesData[0];
        setStatusId((prev) => prev || String(defaultStatus.id));
      }

      if (canManageAll) {
        const [enrollmentsData, coursesData, usersData] = await Promise.all([
          enrollmentService.getAll(),
          courseService.getAll(),
          userService.getAll(),
        ]);
        setAdminEnrollments(enrollmentsData);
        setCourses(coursesData);
        setUsers(usersData);
        if (coursesData.length > 0) {
          setCourseId((prev) => prev || String(coursesData[0].id));
        }
        if (usersData.length > 0) {
          setUserId((prev) => prev || String(usersData[0].id));
        }
      } else if (isTeacher) {
        const myCourses = await courseService.getAll({ mine: true });
        setCourses(myCourses);
        const enrollmentLists = await Promise.all(
          myCourses.map((c) => enrollmentService.getByCourse(c.id))
        );
        setDetailedEnrollments(enrollmentLists.flat());
      } else if (isStudent) {
        const myEnrollments = await enrollmentService.getMine();
        setDetailedEnrollments(myEnrollments);
      }
    } catch (err) {
      setFeedback({
        variant: "error",
        message: getErrorMessage(err, "No fue posible cargar las inscripciones"),
      });
    } finally {
      setLoading(false);
    }
  }, [canManageAll, isStudent, isTeacher]);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  const courseMap = useMemo(() => {
    const map = new Map<number, Course>();
    courses.forEach((c) => map.set(c.id, c));
    return map;
  }, [courses]);

  const userMap = useMemo(() => {
    const map = new Map<number, User>();
    users.forEach((u) => map.set(u.id, u));
    return map;
  }, [users]);

  const statusMap = useMemo(() => {
    const map = new Map<number, InscriptionStatus>();
    statuses.forEach((s) => map.set(s.id, s));
    return map;
  }, [statuses]);

  const rows: EnrollmentRow[] = useMemo(() => {
    if (canManageAll) {
      return adminEnrollments.map((e) => {
        const u = userMap.get(e.user_id);
        const c = courseMap.get(e.course_id);
        const s = statusMap.get(e.inscription_status_id);
        return {
          id: e.id,
          user_id: e.user_id,
          course_id: e.course_id,
          inscription_status_id: e.inscription_status_id,
          created_at: e.created_at,
          studentName: u ? `${u.first_name} ${u.last_name}` : `Usuario #${e.user_id}`,
          studentEmail: u?.email ?? "—",
          courseName: c?.name ?? `Curso #${e.course_id}`,
          statusName: s?.name ?? `#${e.inscription_status_id}`,
        };
      });
    }

    return detailedEnrollments.map((e) => ({
      id: e.id,
      user_id: e.user_id,
      course_id: e.course_id,
      inscription_status_id: e.inscription_status_id,
      created_at: e.created_at,
      studentName: e.user
        ? `${e.user.first_name} ${e.user.last_name}`
        : `Usuario #${e.user_id}`,
      studentEmail: e.user?.email ?? "—",
      courseName: e.course?.name ?? `Curso #${e.course_id}`,
      statusName:
        e.inscription_status?.name ??
        statusMap.get(e.inscription_status_id)?.name ??
        `#${e.inscription_status_id}`,
    }));
  }, [canManageAll, adminEnrollments, detailedEnrollments, userMap, courseMap, statusMap]);

  const filteredRows = useMemo(() => {
    const term = search.trim().toLowerCase();
    return rows.filter((row) => {
      const matchesCourse = !filterCourse || row.course_id === Number(filterCourse);
      const haystack = [
        String(row.id),
        row.studentName,
        row.studentEmail,
        row.courseName,
        row.statusName,
      ]
        .join(" ")
        .toLowerCase();
      return matchesCourse && (!term || haystack.includes(term));
    });
  }, [rows, filterCourse, search]);

  const handleFilterCourseChange = (value: string) => {
    setFilterCourse(value);
    if (value) {
      setSearchParams({ courseId: value });
    } else {
      setSearchParams({});
    }
  };

  const handleCreate = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setFeedback(null);

    if (!courseId || !userId || !statusId) {
      setFeedback({
        variant: "error",
        message: "Selecciona curso, usuario y estado de inscripción.",
      });
      return;
    }

    setSaving(true);
    try {
      await enrollmentService.create({
        course_id: Number(courseId),
        user_id: Number(userId),
        inscription_status_id: Number(statusId),
      });
      setFeedback({
        variant: "success",
        message: "Inscripción registrada correctamente.",
      });
      await loadData();
    } catch (err) {
      setFeedback({
        variant: "error",
        message: getErrorMessage(err, "No fue posible registrar la inscripción"),
      });
    } finally {
      setSaving(false);
    }
  };

  const handleStatusChange = async (enrollmentId: number, newStatusId: number) => {
    setFeedback(null);
    try {
      await enrollmentService.update(enrollmentId, {
        inscription_status_id: newStatusId,
      });
      setFeedback({
        variant: "success",
        message: "Estado de inscripción actualizado.",
      });
      await loadData();
    } catch (err) {
      setFeedback({
        variant: "error",
        message: getErrorMessage(err, "No se pudo actualizar el estado"),
      });
    }
  };

  const handleDelete = async (row: EnrollmentRow) => {
    const message = isStudent
      ? `¿Deseas cancelar tu inscripción en "${row.courseName}"?`
      : `¿Dar de baja a ${row.studentName} del curso "${row.courseName}"?`;
    if (!window.confirm(message)) return;

    setFeedback(null);
    try {
      await enrollmentService.remove(row.id);
      setFeedback({
        variant: "success",
        message: isStudent
          ? "Inscripción cancelada correctamente."
          : "Inscripción eliminada correctamente.",
      });
      await loadData();
    } catch (err) {
      setFeedback({
        variant: "error",
        message: getErrorMessage(err, "No se pudo cancelar la inscripción"),
      });
    }
  };

  const pageTitle = isTeacher
    ? "Estudiantes en mis cursos"
    : isStudent
    ? "Mis inscripciones"
    : "Inscripciones a cursos";

  const pageSubtitle = isTeacher
    ? "Revisa los estudiantes matriculados en tus cursos asignados y actualiza su estado académico."
    : isStudent
    ? "Consulta el estado de los cursos en los que estás matriculado."
    : "Matricula usuarios en cursos con control automático de cupos y estado académico.";

  return (
    <>
      <header className="page-header">
        <div>
          <h1 className="page-title">{pageTitle}</h1>
          <p className="page-subtitle">{pageSubtitle}</p>
        </div>
        <div className="stat-strip">
          <div className="stat-chip">
            <span className="material-symbols-outlined">how_to_reg</span>
            <span>{isStudent ? "Mis matrículas:" : "Total inscripciones:"}</span>
            <strong>{rows.length}</strong>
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

      {canManageAll && (
        <section className="card">
          <div className="card-header">
            <h2 className="card-title">
              <span className="material-symbols-outlined">how_to_reg</span>
              <span>Registrar estudiante en un curso</span>
            </h2>
          </div>

          <form className="card-body" onSubmit={handleCreate}>
            <div className="form-grid">
              <div className="form-field">
                <label className="form-label" htmlFor="enroll-course">
                  Curso
                </label>
                <select
                  id="enroll-course"
                  className="select"
                  value={courseId}
                  onChange={(e) => setCourseId(e.target.value)}
                  required
                >
                  <option value="" disabled>
                    Selecciona un curso
                  </option>
                  {courses.map((c) => {
                    const enrolled = c.enrolled_count ?? 0;
                    const remaining = Math.max(c.quota - enrolled, 0);
                    return (
                      <option key={c.id} value={c.id}>
                        {c.name} ({enrolled}/{c.quota} · {remaining} disp.)
                      </option>
                    );
                  })}
                </select>
              </div>

              <div className="form-field">
                <label className="form-label" htmlFor="enroll-user">
                  Usuario / Estudiante
                </label>
                <select
                  id="enroll-user"
                  className="select"
                  value={userId}
                  onChange={(e) => setUserId(e.target.value)}
                  required
                >
                  <option value="" disabled>
                    Selecciona un usuario
                  </option>
                  {users.map((u) => (
                    <option key={u.id} value={u.id}>
                      {u.first_name} {u.last_name} — {u.email}
                    </option>
                  ))}
                </select>
              </div>

              <div className="form-field">
                <label className="form-label" htmlFor="enroll-status">
                  Estado inicial
                </label>
                <select
                  id="enroll-status"
                  className="select"
                  value={statusId}
                  onChange={(e) => setStatusId(e.target.value)}
                  required
                >
                  <option value="" disabled>
                    Selecciona un estado
                  </option>
                  {statuses.map((s) => (
                    <option key={s.id} value={s.id}>
                      {s.name}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <div className="form-actions">
              <button
                type="submit"
                className="btn btn-primary"
                disabled={saving || courses.length === 0 || users.length === 0}
              >
                <span className="material-symbols-outlined">how_to_reg</span>
                <span>{saving ? "Inscribiendo..." : "Inscribir estudiante"}</span>
              </button>
            </div>
          </form>
        </section>
      )}

      <section className="card">
        <div className="card-header">
          <h2 className="card-title">
            <span className="material-symbols-outlined">fact_check</span>
            <span>
              {isStudent ? "Historial de matrículas" : "Estudiantes inscritos"}
            </span>
          </h2>
          <span className="mono">{filteredRows.length} registros</span>
        </div>

        <div className="table-toolbar">
          <div className="toolbar-filters">
            <div className="input-with-icon search-box">
              <span className="material-symbols-outlined input-leading">search</span>
              <input
                type="text"
                className="input"
                placeholder={
                  isStudent
                    ? "Buscar por curso o estado..."
                    : "Buscar estudiante, correo o curso..."
                }
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
            </div>

            {!isStudent && (
              <select
                className="select filter-select"
                value={filterCourse}
                onChange={(e) => handleFilterCourseChange(e.target.value)}
                aria-label="Filtrar por curso"
              >
                <option value="">
                  {isTeacher ? "Todos mis cursos" : "Todos los cursos"}
                </option>
                {courses.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name}
                  </option>
                ))}
              </select>
            )}
          </div>
        </div>

        <div className="table-wrapper">
          {loading ? (
            <div className="empty-state">
              <span className="material-symbols-outlined">progress_activity</span>
              <p>Cargando inscripciones...</p>
            </div>
          ) : filteredRows.length === 0 ? (
            <div className="empty-state">
              <span className="material-symbols-outlined">assignment_late</span>
              <p>
                {isStudent
                  ? "Todavía no estás inscrito en ningún curso."
                  : isTeacher
                  ? "No hay estudiantes inscritos en tus cursos con los filtros actuales."
                  : "No hay inscripciones registradas con los filtros actuales."}
              </p>
              {isStudent && (
                <Link to="/courses" className="btn btn-primary btn-sm">
                  Explorar catálogo de cursos
                </Link>
              )}
            </div>
          ) : (
            <table className="table">
              <thead>
                <tr>
                  <th>Matrícula</th>
                  {!isStudent && <th>Estudiante</th>}
                  {!isStudent && <th>Correo</th>}
                  <th>Curso</th>
                  <th>Fecha</th>
                  <th>Estado</th>
                  {!isTeacher && <th>Acciones</th>}
                </tr>
              </thead>
              <tbody>
                {filteredRows.map((row) => {
                  const canStudentCancel =
                    isStudent && row.statusName.toUpperCase() === "INSCRITO";

                  return (
                    <tr key={row.id}>
                      <td className="mono">
                        MAT-{String(row.id).padStart(4, "0")}
                      </td>
                      {!isStudent && (
                        <td>
                          <strong>{row.studentName}</strong>
                        </td>
                      )}
                      {!isStudent && <td>{row.studentEmail}</td>}
                      <td>
                        <strong>{row.courseName}</strong>
                      </td>
                      <td className="mono">{formatDate(row.created_at)}</td>
                      <td>
                        <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                          <Badge
                            label={row.statusName}
                            tone={getStatusTone(row.statusName)}
                            dot
                          />
                          {(canManageAll || isTeacher) && (
                            <select
                              className="select status-select-inline"
                              value={row.inscription_status_id}
                              onChange={(e) =>
                                void handleStatusChange(
                                  row.id,
                                  Number(e.target.value)
                                )
                              }
                              aria-label={`Cambiar estado de matrícula ${row.id}`}
                            >
                              {statuses.map((s) => (
                                <option key={s.id} value={s.id}>
                                  {s.name}
                                </option>
                              ))}
                            </select>
                          )}
                        </div>
                      </td>
                      {!isTeacher && (
                        <td>
                          {canManageAll && (
                            <button
                              type="button"
                              className="btn btn-danger-ghost"
                              onClick={() => void handleDelete(row)}
                            >
                              <span className="material-symbols-outlined">
                                person_remove
                              </span>
                              <span>Dar de baja</span>
                            </button>
                          )}
                          {isStudent &&
                            (canStudentCancel ? (
                              <button
                                type="button"
                                className="btn btn-danger-ghost"
                                onClick={() => void handleDelete(row)}
                              >
                                <span className="material-symbols-outlined">
                                  cancel
                                </span>
                                <span>Cancelar</span>
                              </button>
                            ) : (
                              <span className="form-hint">Cerrada</span>
                            ))}
                        </td>
                      )}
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
