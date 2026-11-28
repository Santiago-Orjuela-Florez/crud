from collections.abc import Callable

import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from Backend.src.config.database.session import get_session
from Backend.src.config.security import decode_jwt
from Backend.src.models import UserModel
from Backend.src.repositories import (
    CourseRepository,
    CourseUserRepository,
    InscriptionStatusRepository,
    ModalityRepository,
    ReportRepository,
    RoleRepository,
    UserRepository,
)
from Backend.src.services import (
    AuthUserService,
    AuthUserServiceImpl,
    CourseService,
    CourseServiceImpl,
    CourseUserService,
    CourseUserServiceImpl,
    ForbiddenException,
    InscriptionStatusService,
    InscriptionStatusServiceImpl,
    ModalityService,
    ModalityServiceImpl,
    ReportService,
    ReportServiceImpl,
    RoleService,
    RoleServiceImpl,
    UnauthorizedException,
    UserService,
    UserServiceImpl,
)

bearer_scheme = HTTPBearer()


def get_role_service(session: Session = Depends(get_session)) -> RoleService:
    return RoleServiceImpl(RoleRepository(session))


def get_modality_service(session: Session = Depends(get_session)) -> ModalityService:
    return ModalityServiceImpl(ModalityRepository(session))


def get_inscription_status_service(
    session: Session = Depends(get_session),
) -> InscriptionStatusService:
    return InscriptionStatusServiceImpl(InscriptionStatusRepository(session))


def get_user_service(session: Session = Depends(get_session)) -> UserService:
    return UserServiceImpl(UserRepository(session), RoleRepository(session))


def get_course_service(session: Session = Depends(get_session)) -> CourseService:
    return CourseServiceImpl(
        CourseRepository(session),
        ModalityRepository(session),
        UserRepository(session),
        CourseUserRepository(session),
    )


def get_course_user_service(
    session: Session = Depends(get_session),
) -> CourseUserService:
    return CourseUserServiceImpl(
        CourseUserRepository(session),
        UserRepository(session),
        CourseRepository(session),
        InscriptionStatusRepository(session),
    )


def get_auth_user_service(
    session: Session = Depends(get_session),
) -> AuthUserService:
    return AuthUserServiceImpl(UserRepository(session))


def get_report_service(
    session: Session = Depends(get_session),
) -> ReportService:
    return ReportServiceImpl(ReportRepository(session))


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    session: Session = Depends(get_session),
) -> UserModel:
    try:
        payload = decode_jwt(credentials.credentials)
        user_id = int(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        raise UnauthorizedException("Invalid or expired token")
    user = UserRepository(session).get_by_id(user_id)
    if not user:
        raise UnauthorizedException("User not found")
    return user


def get_user_role_name(user: UserModel) -> str:
    return (user.role.name if user.role else "").upper()


def require_roles(*allowed_roles: str) -> Callable[[UserModel], UserModel]:
    allowed = {role.upper() for role in allowed_roles}

    def role_checker(
        current_user: UserModel = Depends(get_current_user),
    ) -> UserModel:
        if get_user_role_name(current_user) not in allowed:
            raise ForbiddenException(
                f"Access denied. Allowed roles: {', '.join(sorted(allowed))}"
            )
        return current_user

    return role_checker
