export type RoleName = "ADMIN" | "COORDINADOR" | "PROFESOR" | "ESTUDIANTE";

export function normalizeRole(roleName?: string | null): RoleName {
  const upper = (roleName ?? "").toUpperCase();
  if (upper === "ADMIN" || upper === "ADMINISTRADOR") return "ADMIN";
  if (upper === "COORDINADOR") return "COORDINADOR";
  if (upper === "PROFESOR" || upper === "DOCENTE") return "PROFESOR";
  return "ESTUDIANTE";
}

export function canManageCourses(role: RoleName): boolean {
  return role === "ADMIN" || role === "COORDINADOR";
}

export function canAccessUsers(role: RoleName): boolean {
  return role === "ADMIN" || role === "COORDINADOR";
}

export function canDeleteUsers(role: RoleName): boolean {
  return role === "ADMIN";
}

export function canManageAdminUsers(role: RoleName): boolean {
  return role === "ADMIN";
}

export function canManageAllEnrollments(role: RoleName): boolean {
  return role === "ADMIN" || role === "COORDINADOR";
}

export function isTeacherRole(role: RoleName): boolean {
  return role === "PROFESOR";
}

export function isStudentRole(role: RoleName): boolean {
  return role === "ESTUDIANTE";
}

export function canAccessReports(role: RoleName): boolean {
  return role === "ADMIN";
}
