from Backend.src.dto.course_dto.course_schema import (
    CourseBase,
    CourseCreate,
    CourseDetailResponse,
    CourseResponse,
    CourseUpdate,
)
from Backend.src.dto.course_dto.course_user_schema import (
    CourseUserBase,
    CourseUserCreate,
    CourseUserDetailResponse,
    CourseUserResponse,
    CourseUserUpdate,
)
from Backend.src.dto.course_dto.inscription_status_schema import (
    InscriptionStatusBase,
    InscriptionStatusCreate,
    InscriptionStatusResponse,
    InscriptionStatusUpdate,
)
from Backend.src.dto.course_dto.modality_schema import (
    ModalityBase,
    ModalityCreate,
    ModalityResponse,
    ModalityUpdate,
)
from Backend.src.dto.user_dto.role_schema import (
    RoleBase,
    RoleCreate,
    RoleResponse,
    RoleUpdate,
)
from Backend.src.dto.user_dto.user_schema import (
    UserBase,
    UserCreate,
    UserDetailResponse,
    UserResponse,
    UserUpdate,
)

from Backend.src.dto.course_dto.report_schema import (
    CoursesByModalityReport,
    EnrollmentsByModalityReport,
    StudentsByCourseStatusReport,
)
from Backend.src.dto.user_dto.auth_user_schema import (
    LoginResponse,
    LoginRequest,
)

__all__ = [
    "RoleBase",
    "RoleCreate",
    "RoleUpdate",
    "RoleResponse",
    "ModalityBase",
    "ModalityCreate",
    "ModalityUpdate",
    "ModalityResponse",
    "InscriptionStatusBase",
    "InscriptionStatusCreate",
    "InscriptionStatusUpdate",
    "InscriptionStatusResponse",
    "UserBase",
    "UserCreate",
    "UserUpdate",
    "UserResponse",
    "UserDetailResponse",
    "CourseBase",
    "CourseCreate",
    "CourseUpdate",
    "CourseResponse",
    "CourseDetailResponse",
    "CourseUserBase",
    "CourseUserCreate",
    "CourseUserUpdate",
    "CourseUserResponse",
    "CourseUserDetailResponse",
    "LoginRequest",
    "LoginResponse",
    "CoursesByModalityReport",
    "EnrollmentsByModalityReport",
    "StudentsByCourseStatusReport",
]
