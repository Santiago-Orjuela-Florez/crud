from typing import Any

from sqlalchemy import text
from sqlalchemy.orm import Session


class ReportRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_courses_by_modality(self) -> list[dict[str, Any]]:
        query = text(
            """
            SELECT
                m.id AS modality_id,
                m.name AS modality,
                COUNT(c.id) AS total_courses
            FROM modalities m
            LEFT JOIN courses c ON c.modality_id = m.id
            GROUP BY m.id, m.name
            ORDER BY total_courses DESC, m.name ASC
            """
        )
        return [dict(row) for row in self.session.execute(query).mappings().all()]

    def get_enrollments_by_modality(self) -> list[dict[str, Any]]:
        query = text(
            """
            SELECT
                m.id AS modality_id,
                m.name AS modality,
                COUNT(uc.id) AS total_enrollments
            FROM modalities m
            LEFT JOIN courses c ON c.modality_id = m.id
            LEFT JOIN user_course uc ON uc.course_id = c.id
            GROUP BY m.id, m.name
            ORDER BY total_enrollments DESC, m.name ASC
            """
        )
        return [dict(row) for row in self.session.execute(query).mappings().all()]

    def get_students_by_course_and_status(self) -> list[dict[str, Any]]:
        query = text(
            """
            SELECT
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
            ORDER BY c.id ASC, s.id ASC
            """
        )
        return [dict(row) for row in self.session.execute(query).mappings().all()]
