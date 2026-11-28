import React, { useCallback, useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { AlertBanner, AlertVariant } from "../../components/common/AlertBanner";
import {
  Badge,
  getModalityTone,
  getStatusTone,
} from "../../components/common/Badge";
import { useAuth } from "../../hooks/useAuth";
import { catalogService } from "../../services/catalogService";
import { courseService } from "../../services/courseService";
import { enrollmentService } from "../../services/enrollmentService";
import { userService } from "../../services/userService";
import {
  Course,
  EnrollmentDetail,
  InscriptionStatus,
  Modality,
  User,
} from "../../types";
import { getErrorMessage } from "../../utils/formatters";
import {
  canManageCourses,
  isStudentRole,
  isTeacherRole,
  normalizeRole,
} from "../../utils/roles";

interface FeedbackState {
  variant: AlertVariant;
  message: string;
}

export function CoursesPage() {
  const { user } = useAuth();
  const navigate = useNavigate();

  const role = normalizeRole(user?.role?.name);
  const canManage = canManageCourses(role);
  const isTeacher = isTeacherRole(role);
  const isStudent = isStudentRole(role);

  const [courses, setCourses] = useState<Course[]>([]);
  const [modalities, setModalities] = useState<Modality[]>([]);
  const [teachers, setTeachers] = useState<User[]>([]);
  const [myEnrollments, setMyEnrollments] = useState<EnrollmentDetail[]>([]);
  const [statuses, setStatuses] = useState<InscriptionStatus[]>([]);
  const [loading, setLoading] = useState(true);

  const [editingId, setEditingId] = useState<number | null>(null);
  const [name, setName] = useState("");
  const [modalityId, setModalityId] = useState<string>("");
  const [teacherId, setTeacherId] = useState<string>("");
  const [duration, setDuration] = useState<string>("40");
  const [quota, setQuota] = useState<string>("25");
  const [saving, setSaving] = useState(false);
  const [enrollingCourseId, setEnrollingCourseId] = useState<number | null>(null);

  const [search, setSearch] = useState("");
  const [filterModality, setFilterModality] = useState<string>("");
  const [feedback, setFeedback] = useState<FeedbackState | null>(null);

  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const [coursesData, modalitiesData] = await Promise.all([
        courseService.getAll(isTeacher ? { mine: true } : undefined),
        catalogService.getModalities(),
      ]);
      setCourses(coursesData);
      setModalities(modalitiesData);

      if (modalitiesData.length > 0) {
        setModalityId((prev) => prev || String(modalitiesData[0].id));
      }

      if (canManage) {
        const rolesData = await catalogService.getRoles();
        const profRole = rolesData.find((r) =>
          ["PROFESOR", "DOCENTE"].includes(r.name.toUpperCase())
        );
        if (profRole) {
          const profUsers = await userService.getAll(profRole.id);
          setTeachers(profUsers);
        } else {
          setTeachers([]);
        }
      }

      if (isStudent) {
        const [mineData, statusesData] = await Promise.all([
          enrollmentService.getMine(),
          catalogService.getInscriptionStatuses(),
        ]);
        setMyEnrollments(mineData);
        setStatuses(statusesData);
      }
    } catch (err) {
      setFeedback({
        variant: "error",
        message: getErrorMessage(err, "No fue posible cargar los cursos"),
      });
    } finally {
      setLoading(false);
    }
  }, [canManage, isStudent, isTeacher]);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  const modalityMap = useMemo(() => {
    const map = new Map<number, Modality>();
    modalities.forEach((m) => map.set(m.id, m));
    return map;
  }, [modalities]);

  const myEnrollmentByCourse = useMemo(() => {
    const map = new Map<number, EnrollmentDetail>();
    myEnrollments.forEach((e) => map.set(e.course_id, e));
    return map;
  }, [myEnrollments]);

  const totalEnrolled = useMemo(
    () => courses.reduce((sum, c) => sum + (c.enrolled_count ?? 0), 0),
    [courses]
  );

  const filteredCourses = useMemo(() => {
    const term = search.trim().toLowerCase();
    return courses.filter((course) => {
      const matchesModality =
        !filterModality || course.modality_id === Number(filterModality);
      const modalityName = modalityMap.get(course.modality_id)?.name ?? "";
      const teacherName = course.teacher
        ? `${course.teacher.first_name} ${course.teacher.last_name}`
        : "";
      const matchesSearch =
        !term ||
        course.name.toLowerCase().includes(term) ||
        String(course.id).includes(term) ||
        modalityName.toLowerCase().includes(term) ||
        teacherName.toLowerCase().includes(term);
      return matchesModality && matchesSearch;
    });
  }, [courses, search, filterModality, modalityMap]);

  const resetForm = () => {
    setEditingId(null);
    setName("");
    setModalityId(modalities[0] ? String(modalities[0].id) : "");
    setTeacherId("");
    setDuration("40");
    setQuota("25");
  };

  const handleEdit = (course: Course) => {
    setEditingId(course.id);
    setName(course.name);
    setModalityId(String(course.modality_id));
    setTeacherId(course.teacher_id ? String(course.teacher_id) : "");
    setDuration(String(course.duration));
    setQuota(String(course.quota));
    setFeedback(null);
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setFeedback(null);

    const payload = {
      name: name.trim(),
      modality_id: Number(modalityId),
      teacher_id: teacherId ? Number(teacherId) : null,
      duration: Number(duration),
      quota: Number(quota),
    };

    if (
      !payload.name ||
      payload.modality_id <= 0 ||
      payload.duration <= 0 ||
      payload.quota <= 0
    ) {
      setFeedback({
        variant: "error",
        message: "Completa todos los campos con valores válidos mayores a 0.",
      });
      return;
    }

    setSaving(true);
    try {
      if (editingId !== null) {
        await courseService.update(editingId, payload);
        setFeedback({
          variant: "success",
          message: "Curso actualizado correctamente.",
        });
      } else {
        await courseService.create(payload);
        setFeedback({
          variant: "success",
          message: "Curso creado correctamente.",
        });
      }
      resetForm();
      await loadData();
    } catch (err) {
      setFeedback({
        variant: "error",
        message: getErrorMessage(err, "Error al guardar el curso"),
      });
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (course: Course) => {
    const confirmed = window.confirm(`¿Deseas eliminar el curso "${course.name}"?`);
    if (!confirmed) return;

    setFeedback(null);
    try {
      await courseService.remove(course.id);
      if (editingId === course.id) resetForm();
      setFeedback({
        variant: "success",
        message: "Curso eliminado correctamente.",
      });
      await loadData();
    } catch (err) {
      setFeedback({
        variant: "error",
        message: getErrorMessage(
          err,
          "No se pudo eliminar el curso (verifica si tiene estudiantes matriculados)"
        ),
      });
    }
  };

  const handleSelfEnroll = async (course: Course) => {
    if (!user) return;
    const initialStatus =
      statuses.find((s) => s.name.toUpperCase() === "INSCRITO") ?? statuses[0];
    if (!initialStatus) {
      setFeedback({
        variant: "error",
        message: "No hay estados de inscripción configurados.",
      });
      return;
    }

    setFeedback(null);
    setEnrollingCourseId(course.id);
    try {
      await enrollmentService.create({
        user_id: user.id,
        course_id: course.id,
        inscription_status_id: initialStatus.id,
      });
      setFeedback({
        variant: "success",
        message: `Te has inscrito correctamente en "${course.name}".`,
      });
      await loadData();
    } catch (err) {
      setFeedback({
        variant: "error",
        message: getErrorMessage(err, "No fue posible completar la inscripción"),
      });
    } finally {
      setEnrollingCourseId(null);
    }
  };

  const pageTitle = isTeacher
    ? "Mis cursos asignados"
    : isStudent
    ? "Catálogo de cursos"
    : "Gestión de cursos";

  const pageSubtitle = isTeacher
    ? "Consulta tus cursos asignados, cupos ocupados y gestiona el estado de tus estudiantes."
    : isStudent
    ? "Explora la oferta académica disponible e inscríbete directamente en los cursos con cupo."
    : "Crea, edita y asigna profesor titular, modalidad, duración y cupos del catálogo académico.";

  return (
    <>
      <header className="page-header">
        <div>
          <h1 className="page-title">{pageTitle}</h1>
          <p className="page-subtitle">{pageSubtitle}</p>
        </div>
        <div className="stat-strip">
          <div className="stat-chip">
            <span className="material-symbols-outlined">menu_book</span>
            <span>{isTeacher ? "Mis cursos:" : "Cursos:"}</span>
            <strong>{courses.length}</strong>
          </div>
          <div className="stat-chip">
            <span className="material-symbols-outlined">group</span>
            <span>{isStudent ? "Mis inscripciones:" : "Inscritos:"}</span>
            <strong>{isStudent ? myEnrollments.length : totalEnrolled}</strong>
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

      {canManage && (
        <section className="card">
          <div className="card-header">
            <h2 className="card-title">
              <span className="material-symbols-outlined">
                {editingId ? "edit" : "add_circle"}
              </span>
              <span>{editingId ? `Editar curso #${editingId}` : "Crear curso"}</span>
            </h2>
          </div>

          <form className="card-body" onSubmit={handleSubmit}>
            <div className="form-grid">
              <div className="form-field">
                <label className="form-label" htmlFor="course-name">
                  Nombre del curso
                </label>
                <input
                  id="course-name"
                  type="text"
                  className="input"
                  placeholder="Ej. Desarrollo Web con React y FastAPI"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  required
                  maxLength={255}
                />
              </div>

              <div className="form-field">
                <label className="form-label" htmlFor="course-modality">
                  Modalidad
                </label>
                <select
                  id="course-modality"
                  className="select"
                  value={modalityId}
                  onChange={(e) => setModalityId(e.target.value)}
                  required
                >
                  <option value="" disabled>
                    Selecciona una modalidad
                  </option>
                  {modalities.map((m) => (
                    <option key={m.id} value={m.id}>
                      {m.name}
                    </option>
                  ))}
                </select>
              </div>

              <div className="form-field">
                <label className="form-label" htmlFor="course-teacher">
                  Profesor titular (opcional)
                </label>
                <select
                  id="course-teacher"
                  className="select"
                  value={teacherId}
                  onChange={(e) => setTeacherId(e.target.value)}
                >
                  <option value="">Sin asignar</option>
                  {teachers.map((t) => (
                    <option key={t.id} value={t.id}>
                      {t.first_name} {t.last_name} ({t.email})
                    </option>
                  ))}
                </select>
              </div>

              <div className="form-field">
                <label className="form-label" htmlFor="course-duration">
                  Duración (horas)
                </label>
                <input
                  id="course-duration"
                  type="number"
                  min={1}
                  className="input mono"
                  value={duration}
                  onChange={(e) => setDuration(e.target.value)}
                  required
                />
              </div>

              <div className="form-field">
                <label className="form-label" htmlFor="course-quota">
                  Cupo máximo
                </label>
                <input
                  id="course-quota"
                  type="number"
                  min={1}
                  className="input mono"
                  value={quota}
                  onChange={(e) => setQuota(e.target.value)}
                  required
                />
              </div>
            </div>

            <div className="form-actions">
              {editingId !== null && (
                <button type="button" className="btn btn-secondary" onClick={resetForm}>
                  Cancelar edición
                </button>
              )}
              <button type="submit" className="btn btn-primary" disabled={saving}>
                <span className="material-symbols-outlined">
                  {editingId ? "save" : "add"}
                </span>
                <span>
                  {saving
                    ? "Guardando..."
                    : editingId
                    ? "Actualizar curso"
                    : "Guardar curso"}
                </span>
              </button>
            </div>
          </form>
        </section>
      )}

      <section className="card">
        <div className="card-header">
          <h2 className="card-title">
            <span className="material-symbols-outlined">table_rows</span>
            <span>{isTeacher ? "Cursos a tu cargo" : "Catálogo de cursos"}</span>
          </h2>
          <span className="mono">{filteredCourses.length} registros</span>
        </div>

        <div className="table-toolbar">
          <div className="toolbar-filters">
            <div className="input-with-icon search-box">
              <span className="material-symbols-outlined input-leading">search</span>
              <input
                type="text"
                className="input"
                placeholder="Buscar por curso, profesor, ID o modalidad..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
            </div>

            <select
              className="select filter-select"
              value={filterModality}
              onChange={(e) => setFilterModality(e.target.value)}
              aria-label="Filtrar por modalidad"
            >
              <option value="">Todas las modalidades</option>
              {modalities.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.name}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="table-wrapper">
          {loading ? (
            <div className="empty-state">
              <span className="material-symbols-outlined">progress_activity</span>
              <p>Cargando cursos...</p>
            </div>
          ) : filteredCourses.length === 0 ? (
            <div className="empty-state">
              <span className="material-symbols-outlined">menu_book</span>
              <p>
                {isTeacher
                  ? "Aún no tienes cursos asignados. Solicita asignación a un coordinador o administrador."
                  : "No hay cursos registrados con los filtros actuales."}
              </p>
            </div>
          ) : (
            <table className="table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Curso</th>
                  {!isTeacher && <th>Profesor titular</th>}
                  <th>Modalidad</th>
                  <th>Duración</th>
                  <th>Inscritos / Cupo</th>
                  <th>Disponibilidad</th>
                  <th>Acciones</th>
                </tr>
              </thead>
              <tbody>
                {filteredCourses.map((course) => {
                  const modalityName =
                    modalityMap.get(course.modality_id)?.name ??
                    `#${course.modality_id}`;
                  const enrolled = course.enrolled_count ?? 0;
                  const ratio =
                    course.quota > 0 ? Math.min(enrolled / course.quota, 1) : 1;
                  const remaining = Math.max(course.quota - enrolled, 0);
                  const barClass =
                    remaining === 0 ? "full" : ratio >= 0.8 ? "warning" : "";
                  const availability =
                    remaining === 0
                      ? { label: "Sin cupos", tone: "error" as const }
                      : ratio >= 0.8
                      ? { label: `${remaining} disp.`, tone: "warning" as const }
                      : { label: "Disponible", tone: "success" as const };
                  const existingEnrollment = myEnrollmentByCourse.get(course.id);

                  return (
                    <tr key={course.id}>
                      <td className="mono">#{course.id}</td>
                      <td>
                        <strong>{course.name}</strong>
                      </td>
                      {!isTeacher && (
                        <td>
                          {course.teacher ? (
                            `${course.teacher.first_name} ${course.teacher.last_name}`
                          ) : (
                            <span className="form-hint">Sin asignar</span>
                          )}
                        </td>
                      )}
                      <td>
                        <Badge
                          label={modalityName}
                          tone={getModalityTone(modalityName)}
                        />
                      </td>
                      <td className="mono">{course.duration} h</td>
                      <td>
                        <div className="quota-cell">
                          <span className="mono">
                            {enrolled} / {course.quota}
                          </span>
                          <div className="quota-bar">
                            <div
                              className={`quota-fill ${barClass}`}
                              style={{ width: `${Math.round(ratio * 100)}%` }}
                            />
                          </div>
                        </div>
                      </td>
                      <td>
                        <Badge
                          label={availability.label}
                          tone={availability.tone}
                          dot
                        />
                      </td>
                      <td>
                        {canManage && (
                          <div className="actions-cell">
                            <button
                              type="button"
                              className="btn-icon"
                              title="Editar curso"
                              onClick={() => handleEdit(course)}
                            >
                              <span className="material-symbols-outlined">edit</span>
                            </button>
                            <button
                              type="button"
                              className="btn-icon danger"
                              title="Eliminar curso"
                              onClick={() => void handleDelete(course)}
                            >
                              <span className="material-symbols-outlined">delete</span>
                            </button>
                          </div>
                        )}

                        {isTeacher && (
                          <button
                            type="button"
                            className="btn btn-secondary btn-sm"
                            onClick={() =>
                              navigate(`/enrollments?courseId=${course.id}`)
                            }
                          >
                            <span className="material-symbols-outlined">group</span>
                            <span>Ver estudiantes</span>
                          </button>
                        )}

                        {isStudent &&
                          (existingEnrollment ? (
                            <Badge
                              label={
                                existingEnrollment.inscription_status?.name ??
                                "INSCRITO"
                              }
                              tone={getStatusTone(
                                existingEnrollment.inscription_status?.name ??
                                  "INSCRITO"
                              )}
                              dot
                            />
                          ) : (
                            <button
                              type="button"
                              className="btn btn-primary btn-sm"
                              disabled={
                                remaining === 0 || enrollingCourseId === course.id
                              }
                              onClick={() => void handleSelfEnroll(course)}
                            >
                              <span className="material-symbols-outlined">
                                how_to_reg
                              </span>
                              <span>
                                {enrollingCourseId === course.id
                                  ? "Inscribiendo..."
                                  : remaining === 0
                                  ? "Cupo lleno"
                                  : "Inscribirme"}
                              </span>
                            </button>
                          ))}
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
