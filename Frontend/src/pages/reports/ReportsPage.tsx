import React, { useMemo, useState } from "react";
import { AlertBanner, AlertVariant } from "../../components/common/AlertBanner";
import {
  Badge,
  getModalityTone,
  getStatusTone,
} from "../../components/common/Badge";
import { reportService } from "../../services/reportService";
import {
  CoursesByModalityReport,
  EnrollmentsByModalityReport,
  StudentsByCourseStatusReport,
} from "../../types";
import { getErrorMessage } from "../../utils/formatters";

interface FeedbackState {
  variant: AlertVariant;
  message: string;
}

const SQL_COURSES_BY_MODALITY = `SELECT
    m.id AS modality_id,
    m.name AS modality,
    COUNT(c.id) AS total_courses
FROM modalities m
LEFT JOIN courses c ON c.modality_id = m.id
GROUP BY m.id, m.name
ORDER BY total_courses DESC, m.name ASC;`;

const SQL_ENROLLMENTS_BY_MODALITY = `SELECT
    m.id AS modality_id,
    m.name AS modality,
    COUNT(uc.id) AS total_enrollments
FROM modalities m
LEFT JOIN courses c ON c.modality_id = m.id
LEFT JOIN user_course uc ON uc.course_id = c.id
GROUP BY m.id, m.name
ORDER BY total_enrollments DESC, m.name ASC;`;

const SQL_STUDENTS_BY_COURSE_STATUS = `SELECT
    c.id AS course_id,
    c.name AS course_name,
    s.name AS inscription_status,
    COUNT(uc.user_id) AS total_students
FROM courses c
CROSS JOIN inscription_status s
LEFT JOIN user_course uc
    ON uc.course_id = c.id
   AND uc.inscription_status_id = s.id
GROUP BY c.id, c.name, s.id, s.name
ORDER BY c.id ASC, s.id ASC;`;

export function ReportsPage() {
  const [coursesByModality, setCoursesByModality] = useState<
    CoursesByModalityReport[] | null
  >(null);
  const [enrollmentsByModality, setEnrollmentsByModality] = useState<
    EnrollmentsByModalityReport[] | null
  >(null);
  const [studentsByCourseStatus, setStudentsByCourseStatus] = useState<
    StudentsByCourseStatusReport[] | null
  >(null);

  const [loadingCoursesMod, setLoadingCoursesMod] = useState(false);
  const [loadingEnrollMod, setLoadingEnrollMod] = useState(false);
  const [loadingCourseStatus, setLoadingCourseStatus] = useState(false);

  const [showSqlCoursesMod, setShowSqlCoursesMod] = useState(false);
  const [showSqlEnrollMod, setShowSqlEnrollMod] = useState(false);
  const [showSqlCourseStatus, setShowSqlCourseStatus] = useState(false);

  const [selectedCourseFilter, setSelectedCourseFilter] = useState<string>("");
  const [lastRunAt, setLastRunAt] = useState<string | null>(null);
  const [feedback, setFeedback] = useState<FeedbackState | null>(null);

  const markRunTime = () => {
    setLastRunAt(
      new Date().toLocaleTimeString("es-CO", {
        hour: "2-digit",
        minute: "2-digit",
        second: "2-digit",
      })
    );
  };

  const runCoursesByModality = async () => {
    setFeedback(null);
    setLoadingCoursesMod(true);
    try {
      const data = await reportService.getCoursesByModality();
      setCoursesByModality(data);
      markRunTime();
    } catch (err) {
      setFeedback({
        variant: "error",
        message: getErrorMessage(
          err,
          "No fue posible ejecutar la consulta de cursos por modalidad"
        ),
      });
    } finally {
      setLoadingCoursesMod(false);
    }
  };

  const runEnrollmentsByModality = async () => {
    setFeedback(null);
    setLoadingEnrollMod(true);
    try {
      const data = await reportService.getEnrollmentsByModality();
      setEnrollmentsByModality(data);
      markRunTime();
    } catch (err) {
      setFeedback({
        variant: "error",
        message: getErrorMessage(
          err,
          "No fue posible ejecutar la consulta de inscritos por modalidad"
        ),
      });
    } finally {
      setLoadingEnrollMod(false);
    }
  };

  const runStudentsByCourseStatus = async () => {
    setFeedback(null);
    setLoadingCourseStatus(true);
    try {
      const data = await reportService.getStudentsByCourseStatus();
      setStudentsByCourseStatus(data);
      markRunTime();
    } catch (err) {
      setFeedback({
        variant: "error",
        message: getErrorMessage(
          err,
          "No fue posible ejecutar la consulta de estudiantes por estado"
        ),
      });
    } finally {
      setLoadingCourseStatus(false);
    }
  };

  const runAll = async () => {
    setFeedback(null);
    setLoadingCoursesMod(true);
    setLoadingEnrollMod(true);
    setLoadingCourseStatus(true);
    try {
      const [cMod, eMod, sCourse] = await Promise.all([
        reportService.getCoursesByModality(),
        reportService.getEnrollmentsByModality(),
        reportService.getStudentsByCourseStatus(),
      ]);
      setCoursesByModality(cMod);
      setEnrollmentsByModality(eMod);
      setStudentsByCourseStatus(sCourse);
      markRunTime();
      setFeedback({
        variant: "success",
        message: "Las 3 consultas SQL se ejecutaron correctamente en MySQL.",
      });
    } catch (err) {
      setFeedback({
        variant: "error",
        message: getErrorMessage(err, "Error al ejecutar las consultas SQL"),
      });
    } finally {
      setLoadingCoursesMod(false);
      setLoadingEnrollMod(false);
      setLoadingCourseStatus(false);
    }
  };

  const courseOptions = useMemo(() => {
    if (!studentsByCourseStatus) return [];
    const map = new Map<number, string>();
    studentsByCourseStatus.forEach((row) => map.set(row.course_id, row.course_name));
    return Array.from(map.entries()).map(([id, name]) => ({ id, name }));
  }, [studentsByCourseStatus]);

  const filteredCourseStatusRows = useMemo(() => {
    if (!studentsByCourseStatus) return [];
    if (!selectedCourseFilter) return studentsByCourseStatus;
    return studentsByCourseStatus.filter(
      (row) => row.course_id === Number(selectedCourseFilter)
    );
  }, [studentsByCourseStatus, selectedCourseFilter]);

  const anyLoading =
    loadingCoursesMod || loadingEnrollMod || loadingCourseStatus;

  return (
    <>
      <header className="page-header">
        <div>
          <h1 className="page-title">Reportes SQL (Administrador)</h1>
          <p className="page-subtitle">
            Ejecuta en vivo las consultas SQL de agregación (`GROUP BY`) directamente sobre MySQL 8.4.
          </p>
        </div>

        <div className="stat-strip">
          {lastRunAt && (
            <div className="stat-chip">
              <span className="material-symbols-outlined">schedule</span>
              <span>Última ejecución:</span>
              <strong>{lastRunAt}</strong>
            </div>
          )}
          <button
            type="button"
            className="btn btn-primary"
            disabled={anyLoading}
            onClick={() => void runAll()}
          >
            <span className="material-symbols-outlined">play_arrow</span>
            <span>{anyLoading ? "Ejecutando..." : "Ejecutar todas"}</span>
          </button>
        </div>
      </header>

      {feedback && (
        <AlertBanner
          variant={feedback.variant}
          message={feedback.message}
          onClose={() => setFeedback(null)}
        />
      )}

      <div className="reports-two-col">
        {/* Consulta 1: Cursos por modalidad */}
        <section className="card">
          <div className="card-header">
            <h2 className="card-title">
              <span className="material-symbols-outlined">category</span>
              <span>Cursos por modalidad</span>
            </h2>
            <div className="card-header-actions">
              <button
                type="button"
                className="btn btn-secondary btn-sm"
                onClick={() => setShowSqlCoursesMod((prev) => !prev)}
              >
                <span className="material-symbols-outlined">code</span>
                <span>{showSqlCoursesMod ? "Ocultar SQL" : "Ver SQL"}</span>
              </button>
              <button
                type="button"
                className="btn btn-primary btn-sm"
                disabled={loadingCoursesMod}
                onClick={() => void runCoursesByModality()}
              >
                <span className="material-symbols-outlined">play_arrow</span>
                <span>{loadingCoursesMod ? "Ejecutando..." : "Ejecutar"}</span>
              </button>
            </div>
          </div>

          {showSqlCoursesMod && (
            <pre className="sql-preview">{SQL_COURSES_BY_MODALITY}</pre>
          )}

          <div className="table-wrapper">
            {coursesByModality === null ? (
              <div className="empty-state">
                <span className="material-symbols-outlined">database</span>
                <p>Haz clic en &quot;Ejecutar&quot; para consultar el total de cursos por modalidad.</p>
              </div>
            ) : (
              <table className="table">
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Modalidad</th>
                    <th>Total cursos</th>
                  </tr>
                </thead>
                <tbody>
                  {coursesByModality.map((row) => (
                    <tr key={row.modality_id}>
                      <td className="mono">#{row.modality_id}</td>
                      <td>
                        <Badge
                          label={row.modality}
                          tone={getModalityTone(row.modality)}
                        />
                      </td>
                      <td className="mono">
                        <strong>{row.total_courses}</strong>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </section>

        {/* Consulta 2: Inscritos en cursos por modalidad */}
        <section className="card">
          <div className="card-header">
            <h2 className="card-title">
              <span className="material-symbols-outlined">groups</span>
              <span>Inscritos por modalidad</span>
            </h2>
            <div className="card-header-actions">
              <button
                type="button"
                className="btn btn-secondary btn-sm"
                onClick={() => setShowSqlEnrollMod((prev) => !prev)}
              >
                <span className="material-symbols-outlined">code</span>
                <span>{showSqlEnrollMod ? "Ocultar SQL" : "Ver SQL"}</span>
              </button>
              <button
                type="button"
                className="btn btn-primary btn-sm"
                disabled={loadingEnrollMod}
                onClick={() => void runEnrollmentsByModality()}
              >
                <span className="material-symbols-outlined">play_arrow</span>
                <span>{loadingEnrollMod ? "Ejecutando..." : "Ejecutar"}</span>
              </button>
            </div>
          </div>

          {showSqlEnrollMod && (
            <pre className="sql-preview">{SQL_ENROLLMENTS_BY_MODALITY}</pre>
          )}

          <div className="table-wrapper">
            {enrollmentsByModality === null ? (
              <div className="empty-state">
                <span className="material-symbols-outlined">database</span>
                <p>Haz clic en &quot;Ejecutar&quot; para consultar los inscritos agrupados por modalidad.</p>
              </div>
            ) : (
              <table className="table">
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Modalidad</th>
                    <th>Total inscritos</th>
                  </tr>
                </thead>
                <tbody>
                  {enrollmentsByModality.map((row) => (
                    <tr key={row.modality_id}>
                      <td className="mono">#{row.modality_id}</td>
                      <td>
                        <Badge
                          label={row.modality}
                          tone={getModalityTone(row.modality)}
                        />
                      </td>
                      <td className="mono">
                        <strong>{row.total_enrollments}</strong>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </section>
      </div>

      {/* Consulta 3: Estudiantes por estado de matrícula en cada curso */}
      <section className="card">
        <div className="card-header">
          <h2 className="card-title">
            <span className="material-symbols-outlined">fact_check</span>
            <span>Estudiantes por estado de matrícula en cada curso</span>
          </h2>
          <div className="card-header-actions">
            <button
              type="button"
              className="btn btn-secondary btn-sm"
              onClick={() => setShowSqlCourseStatus((prev) => !prev)}
            >
              <span className="material-symbols-outlined">code</span>
              <span>{showSqlCourseStatus ? "Ocultar SQL" : "Ver SQL"}</span>
            </button>
            <button
              type="button"
              className="btn btn-primary btn-sm"
              disabled={loadingCourseStatus}
              onClick={() => void runStudentsByCourseStatus()}
            >
              <span className="material-symbols-outlined">play_arrow</span>
              <span>{loadingCourseStatus ? "Ejecutando..." : "Ejecutar"}</span>
            </button>
          </div>
        </div>

        {showSqlCourseStatus && (
          <pre className="sql-preview">{SQL_STUDENTS_BY_COURSE_STATUS}</pre>
        )}

        {studentsByCourseStatus !== null && courseOptions.length > 0 && (
          <div className="table-toolbar">
            <div className="toolbar-filters">
              <select
                className="select filter-select"
                value={selectedCourseFilter}
                onChange={(e) => setSelectedCourseFilter(e.target.value)}
                aria-label="Filtrar reporte por curso"
              >
                <option value="">Todos los cursos</option>
                {courseOptions.map((c) => (
                  <option key={c.id} value={c.id}>
                    #{c.id} — {c.name}
                  </option>
                ))}
              </select>
            </div>
            <span className="mono">{filteredCourseStatusRows.length} filas</span>
          </div>
        )}

        <div className="table-wrapper">
          {studentsByCourseStatus === null ? (
            <div className="empty-state">
              <span className="material-symbols-outlined">database</span>
              <p>
                Haz clic en &quot;Ejecutar&quot; para consultar el conteo de estudiantes por estado en cada curso (incluye cursos sin matrículas en 0).
              </p>
            </div>
          ) : filteredCourseStatusRows.length === 0 ? (
            <div className="empty-state">
              <span className="material-symbols-outlined">menu_book</span>
              <p>No hay cursos registrados para generar el reporte.</p>
            </div>
          ) : (
            <table className="table">
              <thead>
                <tr>
                  <th>ID Curso</th>
                  <th>Curso</th>
                  <th>Estado de matrícula</th>
                  <th>Total estudiantes</th>
                </tr>
              </thead>
              <tbody>
                {filteredCourseStatusRows.map((row) => (
                  <tr key={`${row.course_id}-${row.inscription_status}`}>
                    <td className="mono">#{row.course_id}</td>
                    <td>
                      <strong>{row.course_name}</strong>
                    </td>
                    <td>
                      <Badge
                        label={row.inscription_status}
                        tone={getStatusTone(row.inscription_status)}
                        dot
                      />
                    </td>
                    <td className="mono">
                      <strong>{row.total_students}</strong>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </section>
    </>
  );
}
