import React from "react";
import { Navigate, Outlet } from "react-router-dom";
import { useAuth } from "../../hooks/useAuth";
import { normalizeRole, RoleName } from "../../utils/roles";

interface RoleRouteProps {
  allowedRoles: RoleName[];
}

export function RoleRoute({ allowedRoles }: RoleRouteProps) {
  const { user } = useAuth();
  const role = normalizeRole(user?.role?.name);

  if (!allowedRoles.includes(role)) {
    return <Navigate to="/courses" replace />;
  }

  return <Outlet />;
}
