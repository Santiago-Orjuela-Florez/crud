from fastapi import Depends
from sqlalchemy.orm import Session

from Backend.src.config.database.session import get_session
from Backend.src.repositories import (
    CourseRepository,
    CourseUserRepository,
    InscriptionStatusRepository,
    ModalityRepository,
    RoleRepository,
    UserRepository,
)
from Backend.src.services import (
    CourseService,
    CourseServiceImpl,
    CourseUserService,
    CourseUserServiceImpl,
    InscriptionStatusService,
    InscriptionStatusServiceImpl,
    ModalityService,
    ModalityServiceImpl,
    RoleService,
    RoleServiceImpl,
    UserService,
    UserServiceImpl,
)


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
    return CourseServiceImpl(CourseRepository(session), ModalityRepository(session))


def get_course_user_service(
    session: Session = Depends(get_session),
) -> CourseUserService:
    return CourseUserServiceImpl(
        CourseUserRepository(session),
        UserRepository(session),
        CourseRepository(session),
        InscriptionStatusRepository(session),
    )
