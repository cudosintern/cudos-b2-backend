from datetime import date
from io import BytesIO
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, File, Header, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse, StreamingResponse
from openpyxl import Workbook, load_workbook
import xlrd
from sqlalchemy import func, or_, text
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.db.models import (
    CudosMapCoursetoCourseInstructor,
    IEMProgram,
    IEMSAcademicBatch,
    IEMSCourseType,
    IEMSCourses,
    IEMSemester,
    IEMSDepartment,
    IEMStudents,
    IEMSUsers,
    QPUpload,
    StudentCourse,
)
from app.utils.auth_helper import get_current_user
from app.utils.http_return_helper import returnException, returnSuccess

router = APIRouter(
    tags=["SEE Data Import"],
    dependencies=[Depends(get_current_user)],
)

UPLOAD_DIR = Path(__file__).resolve().parents[5] / "uploads" / "see_qp"


def _course_owner_name(user: Optional[IEMSUsers]) -> str:
    if not user:
        return "-"
    parts = [user.title, user.first_name, user.middle_name, user.last_name]
    cleaned = [str(part).strip() for part in parts if part and str(part).strip()]
    return " ".join(cleaned) or user.username or "-"


def _get_term(db: Session, term_id: int) -> Optional[IEMSemester]:
    return (
        db.query(IEMSemester)
        .filter(IEMSemester.semester_id == term_id, IEMSemester.status == 1)
        .first()
    )


def _get_course(db: Session, course_id: int) -> Optional[IEMSCourses]:
    return (
        db.query(IEMSCourses)
        .filter(IEMSCourses.crs_id == course_id, IEMSCourses.status == 1)
        .first()
    )


@router.get("/schools")
def school_dropdown(
    db: Session = Depends(get_db),
    org_id: Optional[int] = Header(None),
):
    try:
        query = db.query(IEMSDepartment).filter(IEMSDepartment.status == 1)
        if org_id is not None:
            query = query.filter(
                or_(IEMSDepartment.org_id == org_id, IEMSDepartment.org_id.is_(None))
            )
        rows = query.order_by(IEMSDepartment.dept_name).all()
        return returnSuccess(
            [{"dept_id": row.dept_id, "dept_name": row.dept_name} for row in rows]
        )
    except Exception as exc:
        return returnException(f"Error fetching schools: {str(exc)}")


@router.get("/programs")
def program_dropdown(
    dept_id: int = Query(...),
    db: Session = Depends(get_db),
):
    try:
        rows = (
            db.query(IEMProgram)
            .filter(IEMProgram.dept_id == dept_id, IEMProgram.status == 1)
            .order_by(IEMProgram.pgm_title)
            .all()
        )
        return returnSuccess(
            [{"pgm_id": row.pgm_id, "pgm_title": row.pgm_title} for row in rows]
        )
    except Exception as exc:
        return returnException(f"Error fetching programs: {str(exc)}")


@router.get("/curriculums")
def curriculum_dropdown(
    program_id: int = Query(...),
    db: Session = Depends(get_db),
):
    try:
        rows = (
            db.query(IEMSAcademicBatch)
            .filter(IEMSAcademicBatch.pgm_id == program_id, IEMSAcademicBatch.status == 1)
            .order_by(IEMSAcademicBatch.academic_batch_id.desc())
            .all()
        )
        return returnSuccess(
            [
                {
                    "academic_batch_id": row.academic_batch_id,
                    "academic_batch_code": row.academic_batch_code,
                }
                for row in rows
            ]
        )
    except Exception as exc:
        return returnException(f"Error fetching curriculums: {str(exc)}")


@router.get("/terms")
def term_dropdown(
    curriculum_id: int = Query(...),
    db: Session = Depends(get_db),
):
    try:
        rows = (
            db.query(IEMSemester)
            .filter(IEMSemester.academic_batch_id == curriculum_id, IEMSemester.status == 1)
            .order_by(IEMSemester.semester)
            .all()
        )
        return returnSuccess(
            [
                {
                    "semester_id": row.semester_id,
                    "term_name": row.term_name,
                    "display_name": f"{row.semester} - {row.term_name or row.semester_desc or 'Term'}",
                }
                for row in rows
            ]
        )
    except Exception as exc:
        return returnException(f"Error fetching terms: {str(exc)}")


@router.get("/courses")
def course_grid(
    term_id: int = Query(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        term = _get_term(db, term_id)
        if not term:
            return returnException("Term not found")

        user_id = current_user.get("user_id")
        rows = (
            db.query(
                IEMSCourses,
                IEMSCourseType,
                CudosMapCoursetoCourseInstructor.course_instructor_id.label("course_instructor_id"),
                IEMSUsers,
            )
            .outerjoin(
                IEMSCourseType,
                IEMSCourseType.course_type_id == IEMSCourses.course_type_id,
            )
            .outerjoin(
                CudosMapCoursetoCourseInstructor,
                (CudosMapCoursetoCourseInstructor.crs_id == IEMSCourses.crs_id)
                & (CudosMapCoursetoCourseInstructor.semester_id == term.semester_id),
            )
            .outerjoin(
                IEMSUsers,
                IEMSUsers.id == CudosMapCoursetoCourseInstructor.course_instructor_id,
            )
            .filter(
                IEMSCourses.academic_batch_id == term.academic_batch_id,
                IEMSCourses.semester == term.semester,
                IEMSCourses.status == 1,
            )
            .order_by(IEMSCourses.crs_order.asc(), IEMSCourses.crs_code.asc())
            .all()
        )

        data = []
        for index, (course, course_type, course_instructor_id, owner) in enumerate(rows, start=1):
            has_imported_data = (
                db.query(StudentCourse.std_crs_id)
                .filter(
                    StudentCourse.crs_code == course.crs_code,
                    StudentCourse.semester == course.semester,
                    StudentCourse.is_see_imported == 1,
                )
                .first()
                is not None
            )
            mode = "Practical" if course.lab_course == "1" or course.crs_mode == 1 else "Theory"
            data.append(
                {
                    "course_id": course.crs_id,
                    "course_code": course.crs_code,
                    "course_title": course.crs_title or "",
                    "course_type": (
                        course_type.course_type_desc if course_type and getattr(course_type, "course_type_desc", None) else "Core"
                    ),
                    "credits": course.total_credits or course.credit_hours or 0,
                    "total_marks": course.total_marks or course.see_max_marks or 0,
                    "course_owner": _course_owner_name(owner),
                    "mode": mode,
                    "isOwner": bool(course_instructor_id and course_instructor_id == user_id),
                    "hasImportedData": has_imported_data,
                    "sl_no": index,
                }
            )
        return returnSuccess(data)
    except Exception as exc:
        return returnException(f"Error fetching courses: {str(exc)}")


@router.get("/check-threshold")
def check_threshold(
    course_id: int = Query(...),
    db: Session = Depends(get_db),
):
    try:
        row = db.execute(
            text(
                """
                SELECT alp_id
                FROM cudos_attainment_level_course
                WHERE crs_id = :course_id
                LIMIT 1
                """
            ),
            {"course_id": course_id},
        ).first()
        return returnSuccess({"isDefined": row is not None})
    except Exception as exc:
        return returnException(f"Error checking threshold: {str(exc)}")


@router.get("/download-template")
def download_template(
    course_id: int = Query(...),
    term_id: int = Query(...),
    db: Session = Depends(get_db),
):
    try:
        course = _get_course(db, course_id)
        term = _get_term(db, term_id)
        if not course or not term:
            return returnException("Course or term not found")

        rows = (
            db.query(StudentCourse, IEMStudents)
            .outerjoin(IEMStudents, IEMStudents.regno == StudentCourse.regno)
            .filter(
                StudentCourse.crs_code == course.crs_code,
                StudentCourse.semester == course.semester,
                StudentCourse.is_withdrawn == 0,
                StudentCourse.is_drop == 0,
            )
            .order_by(StudentCourse.usno.asc(), StudentCourse.regno.asc())
            .all()
        )

        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "SEE Import"
        sheet.append(["USN", "Student Name", "SEE Marks", "Remarks"])

        for student_course, student in rows:
            student_name = (student.name if student else None) or ""
            sheet.append([student_course.usno or "", student_name, "", ""])

        stream = BytesIO()
        workbook.save(stream)
        stream.seek(0)
        filename = f"SEE_Template_{course.crs_code}_Term_{term.semester}.xlsx"

        return StreamingResponse(
            stream,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )
    except Exception as exc:
        return returnException(f"Error downloading template: {str(exc)}")


@router.post("/import-marks")
def import_marks(
    course_id: int,
    term_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        course = _get_course(db, course_id)
        term = _get_term(db, term_id)
        if not course or not term:
            return returnException("Course or term not found")

        suffix = Path(file.filename or "").suffix.lower()
        if suffix not in {".xlsx", ".xlsm", ".xls"}:
            return returnException("Only .xls, .xlsx files are supported for SEE import")

        file_bytes = file.file.read()

        # Support both old .xls and new .xlsx formats
        if suffix == ".xls":
            xls_book = xlrd.open_workbook(file_contents=file_bytes)
            xls_sheet = xls_book.sheet_by_index(0)
            # Build rows list: skip header (row 0), yield tuples per row
            def iter_xls_rows():
                for r in range(1, xls_sheet.nrows):
                    row = xls_sheet.row_values(r)
                    # Pad to at least 4 columns
                    while len(row) < 4:
                        row.append(None)
                    yield tuple(row)
            rows_iter = iter_xls_rows()
        else:
            workbook = load_workbook(filename=BytesIO(file_bytes), data_only=True)
            sheet = workbook.active
            rows_iter = sheet.iter_rows(min_row=2, values_only=True)

        imported_rows = []
        user_id = current_user.get("user_id")

        existing_regnos = {
            row.regno: row
            for row in db.query(StudentCourse)
            .filter(
                StudentCourse.crs_code == course.crs_code,
                StudentCourse.semester == course.semester,
            )
            .all()
            if row.regno
        }
        existing_usnos = {
            row.usno: row
            for row in db.query(StudentCourse)
            .filter(
                StudentCourse.crs_code == course.crs_code,
                StudentCourse.semester == course.semester,
            )
            .all()
            if row.usno
        }

        for row_idx, values in enumerate(rows_iter, start=2):
            usn = str(values[0]).strip() if values and values[0] is not None else ""
            student_name = str(values[1]).strip() if len(values) > 1 and values[1] is not None else ""
            see_marks_raw = values[2] if len(values) > 2 else None
            remarks = str(values[3]).strip() if len(values) > 3 and values[3] is not None else None

            # Skip completely empty rows
            if not usn and not student_name and see_marks_raw in (None, ""):
                continue

            # xlrd returns floats for numeric cells – normalise so USN isn't "1234.0"
            if usn.endswith(".0") and usn[:-2].isdigit():
                usn = usn[:-2]
            # xlrd may return marks as float string '85.0' – keep as-is, that's fine

            try:
                see_marks = float(see_marks_raw) if see_marks_raw not in (None, "") else None
            except (TypeError, ValueError):
                return returnException(f"Invalid SEE marks at row {row_idx}")

            student_course = existing_usnos.get(usn)
            regno = student_course.regno if student_course else None
            std_crs_id = student_course.std_crs_id if student_course else None

            if student_course and see_marks is not None:
                student_course.see = see_marks
                student_course.see_actual = see_marks
                student_course.is_see_imported = 1
                student_course.updated_by = user_id

            imported_rows.append(
                {
                    "std_crs_id": std_crs_id,
                    "org_id": course.org_id,
                    "result_year": str(term.academic_end_year or date.today().year),
                    "crs_code": course.crs_code,
                    "event_type": 1,
                    "regno": regno,
                    "usno": usn,
                    "v1": str(see_marks) if see_marks is not None else None,
                    "v2": student_name,  # Store student name from Excel as fallback
                    "remarks": remarks,
                    "user_id": user_id,
                    "is_absentee": 1 if remarks and "absent" in remarks.lower() else 0,
                    "is_mal_practice": 1 if remarks and "mal" in remarks.lower() else 0,
                }
            )

        db.execute(
            text(
                """
                DELETE FROM tmp_see
                WHERE crs_code = :crs_code AND user_id = :user_id
                """
            ),
            {"crs_code": course.crs_code, "user_id": user_id},
        )

        for payload in imported_rows:
            db.execute(
                text(
                    """
                    INSERT INTO tmp_see (
                        std_crs_id, org_id, result_year, crs_code, event_type, regno, usno,
                        v1, v2, remarks, user_id, is_absentee, is_mal_practice
                    ) VALUES (
                        :std_crs_id, :org_id, :result_year, :crs_code, :event_type, :regno, :usno,
                        :v1, :v2, :remarks, :user_id, :is_absentee, :is_mal_practice
                    )
                    """
                ),
                payload,
            )

        db.commit()
        return returnSuccess(
            {"imported": len(imported_rows), "course_id": course_id, "term_id": term_id},
            message="SEE marks imported successfully",
        )
    except HTTPException:
        db.rollback()
        raise
    except Exception as exc:
        db.rollback()
        return returnException(f"Error importing SEE marks: {str(exc)}")


@router.delete("/discard-import")
def discard_import(
    course_id: int = Query(...),
    term_id: int = Query(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """Remove tmp_see rows for this user+course and reset the is_see_imported flag."""
    try:
        course = _get_course(db, course_id)
        if not course:
            return returnException("Course not found")

        user_id = current_user.get("user_id")

        # 1. Clear tmp_see draft rows
        db.execute(
            text(
                """
                DELETE FROM tmp_see
                WHERE crs_code = :crs_code AND user_id = :user_id
                """
            ),
            {"crs_code": course.crs_code, "user_id": user_id},
        )

        # 2. Roll back the is_see_imported flag on StudentCourse rows that
        #    were updated by this user in the same session (best-effort)
        db.execute(
            text(
                """
                UPDATE iems_student_courses
                SET see = NULL,
                    see_actual = NULL,
                    is_see_imported = 0,
                    updated_by = :user_id
                WHERE crs_code = :crs_code
                  AND updated_by = :user_id
                  AND is_see_imported = 1
                """
            ),
            {"crs_code": course.crs_code, "user_id": user_id},
        )

        db.commit()
        return returnSuccess(None, message="Import data discarded successfully")
    except Exception as exc:
        db.rollback()
        return returnException(f"Error discarding import: {str(exc)}")



@router.get("/view-imported")
def view_imported_marks(
    course_id: int = Query(...),
    term_id: int = Query(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        course = _get_course(db, course_id)
        term = _get_term(db, term_id)
        if not course or not term:
            return returnException("Course or term not found")

        user_id = current_user.get("user_id")
        rows = db.execute(
            text(
                """
                SELECT
                    t.usno AS usn,
                    COALESCE(NULLIF(s.name, ''), NULLIF(t.v2, ''), '') AS student_name,
                    t.v1 AS see_marks,
                    t.remarks
                FROM tmp_see t
                LEFT JOIN iems_students s ON s.usno = t.usno
                WHERE t.crs_code = :crs_code
                  AND t.user_id = :user_id
                ORDER BY t.usno
                """
            ),
            {"crs_code": course.crs_code, "user_id": user_id},
        ).fetchall()

        data = []
        for row in rows:
            item = dict(row._mapping)
            item["total"] = item.get("see_marks")
            data.append(item)
        return returnSuccess(data)
    except Exception as exc:
        return returnException(f"Error fetching imported SEE marks: {str(exc)}")


@router.post("/upload-qp")
def upload_qp(
    course_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        course = _get_course(db, course_id)
        if not course:
            return returnException("Course not found")

        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        filename = f"{course.crs_code}_{date.today().isoformat()}_{file.filename}"
        destination = UPLOAD_DIR / filename
        destination.write_bytes(file.file.read())

        db.add(
            QPUpload(
                academic_batch_id=course.academic_batch_id,
                semester_id=None,
                crs_id=course.crs_id,
                qpd_type=1,
                file_name=filename,
                upload_by=current_user.get("user_id"),
                uplaod_date=date.today(),
            )
        )
        db.commit()
        return returnSuccess({"file_name": filename}, message="QP uploaded successfully")
    except Exception as exc:
        db.rollback()
        return returnException(f"Error uploading QP: {str(exc)}")


@router.get("/get-qp")
def get_qp(
    course_id: int = Query(...),
    db: Session = Depends(get_db),
):
    try:
        record = (
            db.query(QPUpload)
            .filter(QPUpload.crs_id == course_id, QPUpload.qpd_type == 1)
            .order_by(QPUpload.doc_id.desc())
            .first()
        )
        if not record:
            return returnSuccess(None, message="No QP found")

        return returnSuccess({"doc_id": record.doc_id, "file_name": record.file_name})
    except Exception as exc:
        return returnException(f"Error fetching QP: {str(exc)}")


@router.get("/view-qp/{doc_id}")
def view_qp(
    doc_id: int,
    db: Session = Depends(get_db),
):
    try:
        record = db.query(QPUpload).filter(QPUpload.doc_id == doc_id).first()
        if not record:
            return returnException("File record not found")

        file_path = UPLOAD_DIR / record.file_name
        if not file_path.exists():
            return returnException("Physical file not found on server")

        return FileResponse(
            path=str(file_path),
            filename=record.file_name,
            media_type="application/pdf",
        )
    except Exception as exc:
        return returnException(f"Error retrieving file: {str(exc)}")
