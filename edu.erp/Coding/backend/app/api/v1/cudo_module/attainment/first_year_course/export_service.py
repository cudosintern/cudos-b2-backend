"""
Service for PDF/DOCX export generation.
"""

import os
import tempfile
import base64
import io
from datetime import datetime
from typing import Dict, Any, Optional, List
from fastapi import HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import text

# Import database models
from app.db.models import (
    IEMSCourses,
    IEMSemester,
    IEMSAcademicBatch,
    IEMSDepartment,
    IEMProgram,
    IEMOrganisation,
    MasterTypeDetails,
    IEMSAssessmentOccasions,
    CudosQpDefinition,
    CudosClo,
)

# Helper functions for export generation
def save_chart_image(base64_data: str) -> str:
    """Save a base64 chart image to a temporary file and return the file path."""
    if not base64_data:
        return ""
    if base64_data.startswith("data:image"):
        base64_data = base64_data.split(",")[1]
    image_data = base64.b64decode(base64_data)
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".png")
    temp_file.write(image_data)
    temp_file.close()
    return temp_file.name


def get_export_filename(prefix: str = "attainment_report") -> str:
    """Generate a unique filename for export."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{prefix}_{timestamp}"


def get_export_path(filename: str, extension: str) -> str:
    """Get the full path for export file."""
    upload_dir = "uploads"
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir, exist_ok=True)
    return os.path.join(upload_dir, f"{filename}.{extension}")


def format_number_for_export(value: float, decimals: int = 2) -> str:
    """Format a number for export."""
    if value is None:
        return "-"
    return f"{round(value, decimals)}"


def format_percentage_for_export(value: float, decimals: int = 2) -> str:
    """Format a percentage for export."""
    if value is None:
        return "-"
    return f"{round(value, decimals)}%"


def get_co_code_from_clo_id(clo_id: int, clo_data: dict) -> str:
    """Get CO code from CLO ID."""
    return clo_data.get("clo_code", f"CO{clo_id}")


def get_co_statement_from_clo_id(clo_id: int, clo_data: dict) -> str:
    """Get CO statement from CLO ID."""
    return clo_data.get("clo_statement", "")


class ExportService:
    """Service for generating exports."""

    def __init__(self, db: Session):
        self.db = db
        from app.api.v1.cudo_module.attainment.first_year_course.first_year_course_api import (
            AttainmentService,
            CourseService,
            AggregationService
        )
        self.attainment_service = AttainmentService(db)
        self.course_service = CourseService(db)
        self.aggregation_service = AggregationService()

    def generate_export(
        self,
        export_type: str,
        tab_name: str,
        filters: Dict[str, Any],
        chart_image_base64: Optional[str] = None,
        org_id: Optional[int] = None,
    ) -> StreamingResponse:
        """
        Generate export (PDF or DOCX) for a given tab.
        """
        if export_type not in ["pdf", "doc", "docx"]:
            raise HTTPException(status_code=400, detail="Invalid export type. Must be 'pdf', 'doc', or 'docx'.")

        # Fetch metadata
        metadata = self._get_metadata(filters)
        
        # Decode base64 chart image to temp file if provided
        chart_file_path = None
        if chart_image_base64:
            if "," in chart_image_base64:
                _, base64_data = chart_image_base64.split(",", 1)
            else:
                base64_data = chart_image_base64
            try:
                img_data = base64.b64decode(base64_data)
                with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as temp_file:
                    temp_file.write(img_data)
                    chart_file_path = temp_file.name
            except Exception as e:
                print(f"Error decoding chart image: {e}")

        try:
            if export_type == "pdf":
                buf = self._generate_pdf(tab_name, filters, metadata, chart_file_path, org_id)
                filename = f"{get_export_filename(tab_name)}.pdf"
                media_type = "application/pdf"
            else:
                buf = self._generate_docx(tab_name, filters, metadata, chart_file_path, org_id)
                filename = f"{get_export_filename(tab_name)}.docx"
                media_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            
            buf.seek(0)
            return StreamingResponse(
                buf,
                media_type=media_type,
                headers={"Content-Disposition": f"attachment; filename={filename}"}
            )
        finally:
            # Clean up temp chart image file
            if chart_file_path and os.path.exists(chart_file_path):
                try:
                    os.remove(chart_file_path)
                except Exception:
                    pass

    def _get_metadata(self, filters: Dict[str, Any]) -> Dict[str, Any]:
        """Fetch metadata details for export header/footer and title blocks."""
        db = self.db
        
        # 1. Curriculum
        curriculum = db.query(IEMSAcademicBatch).filter(IEMSAcademicBatch.academic_batch_id == filters.get("crclm_id")).first()
        curriculum_name = f"{curriculum.academic_batch_code} - {curriculum.academic_batch_desc}" if curriculum else f"ID: {filters.get('crclm_id')}"
        
        # 2. Term
        term = db.query(IEMSemester).filter(IEMSemester.semester_id == filters.get("term_id")).first()
        term_name = term.term_name or f"Semester {term.semester}" if term else f"ID: {filters.get('term_id')}"
        
        # 3. Course
        course = db.query(IEMSCourses).filter(IEMSCourses.crs_id == filters.get("course_id")).first()
        course_name = f"{course.crs_code} - {course.crs_title}" if course else f"ID: {filters.get('course_id')}"
        course_code = course.crs_code if course else ""
        cia_weightage = course.cia_weightage if course else 50
        see_weightage = course.see_weightage if course else 50

        # 4. Section (if applicable)
        section_name = ""
        if filters.get("section_id"):
            sec = db.query(MasterTypeDetails).filter(MasterTypeDetails.mt_details_id == filters.get("section_id")).first()
            if sec:
                section_name = sec.mt_details_name

        # 5. Occasions (if applicable)
        occasion_names = "All Occasions"
        if filters.get("occasion_ids"):
            occasions = db.query(IEMSAssessmentOccasions).filter(IEMSAssessmentOccasions.ao_id.in_(filters.get("occasion_ids"))).all()
            if occasions:
                occasion_names = ", ".join([o.ao_name for o in occasions])

        # 6. Departments (if applicable)
        dept_names = "All"
        if filters.get("department_ids"):
            dept_names = ", ".join(filters.get("department_ids"))

        # 7. Org, Department Name, Program Title, and Logo
        org_name = ""
        dept_name = None
        pgm_title = None
        org_logo_file = None
        
        if course:
            org_row = db.execute(text(
                "SELECT org_name, org_logo, profile_image "
                "FROM iems_organisation "
                "WHERE org_id = :org_id "
                "LIMIT 1"
            ), {"org_id": course.org_id}).first()
            
            if org_row:
                org_mapping = org_row._mapping
                org_name = org_mapping.get("org_name") or ""
                org_logo_file = org_mapping.get("profile_image") or org_mapping.get("org_logo")
            
            if course.department_id:
                dept_row = db.execute(text("SELECT dept_name FROM iems_department WHERE dept_id = :dept_id LIMIT 1"), {"dept_id": course.department_id}).first()
                if dept_row:
                    dept_name = dept_row[0]
            
            if course.program_id:
                pgm_row = db.execute(text("SELECT pgm_title FROM iems_program WHERE pgm_id = :pgm_id LIMIT 1"), {"pgm_id": course.program_id}).first()
                if pgm_row:
                    pgm_title = pgm_row[0]

        logo_path = None
        if org_logo_file:
            logo_path = os.path.join("uploads", "org", org_logo_file)
            if not os.path.exists(logo_path):
                logo_path = None
        if not logo_path:
            fallback = os.path.join("uploads", "org", "logo.png")
            if os.path.exists(fallback):
                logo_path = fallback

        return {
            "curriculum_name": curriculum_name,
            "term_name": term_name,
            "course_name": course_name,
            "course_code": course_code,
            "cia_weightage": cia_weightage,
            "see_weightage": see_weightage,
            "section_name": section_name,
            "occasion_names": occasion_names,
            "dept_names": dept_names,
            "org_name": org_name,
            "dept_name": dept_name,
            "pgm_title": pgm_title,
            "logo_path": logo_path,
        }

    # ============================================================
    # PDF GENERATION (ReportLab)
    # ============================================================
    def _generate_pdf(
        self,
        tab_name: str,
        filters: Dict[str, Any],
        meta: Dict[str, Any],
        chart_file_path: Optional[str],
        org_id: Optional[int],
    ) -> io.BytesIO:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.pdfgen import canvas

        # Thread-safe Canvas factory function to pass metadata to NumberedCanvas
        def make_numbered_canvas(o_name, d_name, p_title, l_path):
            class NumberedCanvas(canvas.Canvas):
                def __init__(self, *args, **kwargs):
                    super().__init__(*args, **kwargs)
                    self._saved_page_states = []

                def showPage(self):
                    state = dict(self.__dict__)
                    state['_codeStack'] = list(self._codeStack)
                    self._saved_page_states.append(state)
                    self._startPage()

                def save(self):
                    num_pages = len(self._saved_page_states)
                    for state in self._saved_page_states:
                        self.__dict__.update(state)
                        self._codeStack = list(state['_codeStack'])
                        self.draw_page_decorations(num_pages)
                        super().showPage()
                    super().save()

                def draw_page_decorations(self, page_count):
                    self.saveState()
                    width, height = self._pagesize
                    margin = 54  # 0.75 in margin

                    # Draw institution header text centered (3 separate lines)
                    self.setFont("Times-Roman", 11)
                    self.setFillColor(colors.black)
                    self.drawCentredString(width / 2, height - 52, o_name or "Institution")

                    if d_name:
                        self.setFont("Times-Roman", 9.5)
                        self.drawCentredString(width / 2, height - 65, d_name)

                    if p_title:
                        self.setFont("Times-Roman", 9.5)
                        self.drawCentredString(width / 2, height - 78, p_title)

                    # Draw logo if available (aligned with the text but keeping logo disabled if not found)
                    if l_path and os.path.exists(l_path):
                        try:
                            self.drawImage(l_path, margin, height - 87, width=40, height=40, mask='auto')
                        except Exception:
                            pass

                    # Draw header separator line (BLACK)
                    self.setStrokeColor(colors.black)
                    self.setLineWidth(1.0)
                    self.line(margin, height - 90, width - margin, height - 90)

                    # 2. Draw bottom border line (Thin Gray Line above footer text)
                    self.setStrokeColor(colors.HexColor('#999999'))
                    self.setLineWidth(0.5)
                    self.line(margin, 45, width - margin, 45)

                    # Draw page number (just the integer)
                    self.setFont("Times-Roman", 8)
                    self.setFillColor(colors.black)
                    self.drawRightString(width - margin, 30, str(self._pageNumber))
                    
                    # Draw footer center text: "Powered by www.ioncudos.com"
                    self.drawCentredString(width / 2, 30, "Powered by www.ioncudos.com")
                    self.restoreState()
            return NumberedCanvas

        buf = io.BytesIO()
        doc = SimpleDocTemplate(
            buf,
            pagesize=A4,
            topMargin=110,
            bottomMargin=90,
            leftMargin=54,
            rightMargin=54,
        )
        
        styles = getSampleStyleSheet()
        
        title_style = ParagraphStyle(
            'ReportTitle',
            parent=styles['Heading1'],
            fontName='Times-Bold',
            fontSize=13,
            textColor=colors.HexColor('#c2272d'),
            spaceBefore=5,
            spaceAfter=10,
            alignment=0
        )
        section_style = ParagraphStyle(
            'SectionHeader',
            parent=styles['Heading2'],
            fontName='Times-Bold',
            fontSize=11,
            textColor=colors.HexColor('#1f4e5b'),
            spaceBefore=12,
            spaceAfter=6,
            keepWithNext=True
        )
        meta_label_style = ParagraphStyle(
            'MetaLabel',
            parent=styles['Normal'],
            fontName='Times-Bold',
            fontSize=9,
            textColor=colors.black
        )
        meta_val_style = ParagraphStyle(
            'MetaVal',
            parent=styles['Normal'],
            fontName='Times-Roman',
            fontSize=9,
            textColor=colors.black
        )
        th_header_style = ParagraphStyle(
            'ThHeader',
            parent=styles['Normal'],
            fontName='Times-Bold',
            fontSize=9,
            textColor=colors.black,
            leading=11
        )
        th_header_center = ParagraphStyle(
            'ThHeaderCenter',
            parent=th_header_style,
            alignment=1
        )
        tb_cell_style = ParagraphStyle(
            'TbCell',
            parent=styles['Normal'],
            fontName='Times-Roman',
            fontSize=8.5,
            textColor=colors.black,
            leading=11
        )
        tb_cell_center = ParagraphStyle(
            'TbCellCenter',
            parent=tb_cell_style,
            alignment=1
        )
        tb_cell_right = ParagraphStyle(
            'TbCellRight',
            parent=tb_cell_style,
            alignment=2
        )
        note_text_style = ParagraphStyle(
            'NoteText',
            parent=styles['Normal'],
            fontName='Times-Roman',
            fontSize=8.5,
            textColor=colors.black,
            leading=11
        )
        
        table_style = TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ('LINEABOVE', (0, 0), (-1, 0), 0.5, colors.HexColor('#999999')),
            ('LINEBELOW', (0, 0), (-1, 0), 0.5, colors.HexColor('#999999')),
            ('LINEBELOW', (0, -1), (-1, -1), 0.5, colors.HexColor('#999999')),
            ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dddddd')),
            ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#dddddd')),
        ])

        story = []

        if tab_name == "direct_attainment":
            # Direct Attainment PDF (CCE Tab)
            story.append(Paragraph("First Year Course Outcomes (COs) Attainment", title_style))
            
            # Fetch data
            direct_data = self.attainment_service.get_direct_attainment(
                crclm_id=filters.get("crclm_id"),
                term_id=filters.get("term_id"),
                course_id=filters.get("course_id"),
                section_id=filters.get("section_id"),
                occasion_ids=filters.get("occasion_ids", []),
                department_ids=filters.get("department_ids", []),
                occasion_not_selected=filters.get("occasion_not_selected", 1),
                org_id=org_id,
                tier=filters.get("tier", "TIER-II"),
            )
            
            # Metadata Table
            meta_table_data = [
                [Paragraph("Curriculum:", meta_label_style), Paragraph(meta["curriculum_name"], meta_val_style),
                 Paragraph("Term:", meta_label_style), Paragraph(meta["term_name"], meta_val_style)],
                [Paragraph("Course:", meta_label_style), Paragraph(meta["course_name"], meta_val_style),
                 Paragraph("Section:", meta_label_style), Paragraph(meta["section_name"], meta_val_style)],
                [Paragraph("CCE Occasion:", meta_label_style), Paragraph(meta["occasion_names"], meta_val_style),
                 Paragraph("Student Department:", meta_label_style), Paragraph(meta["dept_names"], meta_val_style)]
            ]
            meta_table = Table(meta_table_data, colWidths=[90, 153, 90, 154])
            meta_table.setStyle(TableStyle([
                ('VALIGN', (0,0), (-1,-1), 'TOP'),
                ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#f9fafb')),
                ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#cccccc')),
                ('LINEBELOW', (0, 0), (-1, -2), 0.5, colors.HexColor('#e5e7eb')),
                ('LINEAFTER', (1, 0), (1, -1), 0.5, colors.HexColor('#e5e7eb')),
                ('BOTTOMPADDING', (0,0), (-1,-1), 6),
                ('TOPPADDING', (0,0), (-1,-1), 6),
                ('LEFTPADDING', (0,0), (-1,-1), 10),
                ('RIGHTPADDING', (0,0), (-1,-1), 10),
            ]))
            story.append(meta_table)
            story.append(Spacer(1, 10))

            # Embedded graph image if available
            if chart_file_path and os.path.exists(chart_file_path):
                img_flowable = Image(chart_file_path, width=450, height=200)
                chart_table = Table([[img_flowable]], colWidths=[487])
                chart_table.setStyle(TableStyle([
                    ('ALIGN', (0,0), (-1,-1), 'CENTER'),
                    ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
                ]))
                story.append(Paragraph("Direct Attainment / Target Levels", section_style))
                story.append(chart_table)
                story.append(Spacer(1, 10))

            levels = self.attainment_service.master_repo.get_attainment_levels_for_course(
                filters.get("crclm_id"), filters.get("term_id"), filters.get("course_id")
            )
            
            levels_data = [[
                Paragraph("Sl No.", th_header_center),
                Paragraph("Attainment Level Name", th_header_style),
                Paragraph("Attainment Level Value", th_header_center),
                Paragraph("Target Text", th_header_style)
            ]]
            
            if levels:
                for idx, lvl in enumerate(levels):
                    target_desc = f"{lvl['cia_direct_percentage']}% students scoring {lvl['conditional_opr']} {lvl['cia_target_percentage']}% marks out of relevant maximum marks."
                    levels_data.append([
                        Paragraph(str(idx + 1), tb_cell_center),
                        Paragraph(lvl["attainment_level_name_alias"] or lvl["attainment_level_name"], tb_cell_style),
                        Paragraph(str(lvl["attainment_level_value"]), tb_cell_center),
                        Paragraph(target_desc, tb_cell_style),
                    ])
            else:
                # Static fallback target levels
                static_levels = [
                    {"level_name": "Zero", "level_value": 0, "target_text": "0% students scoring >= 50% marks"},
                    {"level_name": "Low", "level_value": 1, "target_text": "50% students scoring >= 50% marks"},
                    {"level_name": "Medium", "level_value": 2, "target_text": "60% students scoring >= 50% marks"},
                    {"level_name": "High", "level_value": 3, "target_text": "70% students scoring >= 50% marks"},
                ]
                for idx, lvl in enumerate(static_levels):
                    levels_data.append([
                        Paragraph(str(idx + 1), tb_cell_center),
                        Paragraph(lvl["level_name"], tb_cell_style),
                        Paragraph(str(lvl["level_value"]), tb_cell_center),
                        Paragraph(lvl["target_text"], tb_cell_style),
                    ])

            levels_table = Table(levels_data, colWidths=[40, 120, 100, 227], repeatRows=1)
            levels_table.setStyle(table_style)
            story.append(levels_table)
            story.append(Spacer(1, 12))

            # 2. COs Attainment
            story.append(Paragraph("Course Outcomes(COs) Attainment", section_style))
            calc_data = [[
                Paragraph("Sl No.", th_header_center),
                Paragraph("CO Code", th_header_center),
                Paragraph("Threshold based Attainment %", th_header_center),
                Paragraph("Attainment Level", th_header_center),
                Paragraph("Average based Attainment %", th_header_center)
            ]]
            
            for idx, row in enumerate(direct_data.get("rows", [])):
                calc_data.append([
                    Paragraph(str(idx + 1), tb_cell_center),
                    Paragraph(row["clo_code"], tb_cell_center),
                    Paragraph(f"{row['threshold_percent']:.2f}%", tb_cell_right),
                    Paragraph(str(row["attainment_level"] or 0), tb_cell_right),
                    Paragraph(f"{row['average_attainment']:.2f}%", tb_cell_right),
                ])
                
            calc_table = Table(calc_data, colWidths=[40, 120, 120, 90, 117], repeatRows=1)
            calc_table.setStyle(table_style)
            story.append(calc_table)
            story.append(Spacer(1, 6))

            # Summary metrics (split on separate lines)
            rows = direct_data.get("rows", [])
            avg_list = [r.get("average_attainment") or 0.0 for r in rows if r.get("average_attainment") is not None]
            actual_val = sum(avg_list) / len(avg_list) if avg_list else 0.0
            weighted_val = actual_val * meta.get("cia_weightage", 50) / 100.0
            story.append(Paragraph(f"<b>Actual Course Attainment:</b> {actual_val:.2f} %", meta_val_style))
            story.append(Paragraph(f"<b>Course Attainment After Weightage:</b> {weighted_val:.2f} %", meta_val_style))
            story.append(Spacer(1, 10))

            # Note box Table
            note_table_data = [
                [Paragraph("<b>Note</b>", th_header_center)],
                [Paragraph(
                    "The above bar graph depicts the overall class performance with respect to the "
                    "Threshold % for individual Course Outcomes (COs). The Average based Attainment % "
                    "is calculated using the below formula.<br/><br/>"
                    "<b>For Attainment % = Average Secured Attainment Percentage of Attempted Students .</b>",
                    note_text_style
                )]
            ]
            note_table = Table(note_table_data, colWidths=[487])
            note_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, 0), colors.HexColor('#f3f4f6')),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#cccccc')),
                ('LINEBELOW', (0, 0), (0, 0), 0.5, colors.HexColor('#cccccc')),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('LEFTPADDING', (0, 0), (-1, -1), 10),
                ('RIGHTPADDING', (0, 0), (-1, -1), 10),
            ]))
            story.append(note_table)
            story.append(Spacer(1, 10))

            # Student Details Table
            story.append(Paragraph("Student Details", section_style))
            student_data = [[
                Paragraph("Sl No.", th_header_center),
                Paragraph("Department", th_header_center),
                Paragraph("Student PNR/USN", th_header_style),
                Paragraph("Student Name", th_header_style),
                Paragraph("Email", th_header_style)
            ]]
            
            for idx, student in enumerate(direct_data.get("students", [])):
                student_data.append([
                    Paragraph(str(idx + 1), tb_cell_center),
                    Paragraph(student.get("department", ""), tb_cell_center),
                    Paragraph(student.get("usn", ""), tb_cell_style),
                    Paragraph(student.get("student_name", ""), tb_cell_style),
                    Paragraph(student.get("email", ""), tb_cell_style),
                ])
                
            student_table = Table(student_data, colWidths=[40, 90, 100, 137, 120], repeatRows=1)
            student_table.setStyle(table_style)
            story.append(student_table)

            # Warnings if any
            if direct_data.get("warnings"):
                story.append(Spacer(1, 12))
                story.append(Paragraph("Warnings", section_style))
                for w in direct_data.get("warnings", []):
                    story.append(Paragraph(f"- {w}", note_text_style))

        else:
            # Course Attainment PDF (Course Tab)
            story.append(Paragraph("First Year Course Outcomes (COs) Attainment", title_style))
            
            # Fetch data
            course_data = self.attainment_service.get_course_attainment(
                crclm_id=filters.get("crclm_id"),
                term_id=filters.get("term_id"),
                course_id=filters.get("course_id"),
                type_values=filters.get("type_values", []),
                type_not_selected=filters.get("type_not_selected", 1),
                department_ids=filters.get("department_ids", []),
                org_id=org_id,
                tier=filters.get("tier", "TIER-II"),
            )
            
            # Metadata Table
            types_str = ", ".join([t.value if hasattr(t, 'value') else t for t in filters.get("type_values", [])]) or "All Types"
            meta_table_data = [
                [Paragraph("Curriculum:", meta_label_style), Paragraph(meta["curriculum_name"], meta_val_style),
                 Paragraph("Term:", meta_label_style), Paragraph(meta["term_name"], meta_val_style)],
                [Paragraph("Course:", meta_label_style), Paragraph(meta["course_name"], meta_val_style),
                 Paragraph("Type:", meta_label_style), Paragraph(types_str, meta_val_style)],
                [Paragraph("Student Department:", meta_label_style), Paragraph(meta["dept_names"], meta_val_style),
                 Paragraph("", meta_label_style), Paragraph("", meta_val_style)]
            ]
            meta_table = Table(meta_table_data, colWidths=[90, 153, 90, 154])
            meta_table.setStyle(TableStyle([
                ('VALIGN', (0,0), (-1,-1), 'TOP'),
                ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#f9fafb')),
                ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#cccccc')),
                ('LINEBELOW', (0, 0), (-1, -2), 0.5, colors.HexColor('#e5e7eb')),
                ('LINEAFTER', (1, 0), (1, -1), 0.5, colors.HexColor('#e5e7eb')),
                ('BOTTOMPADDING', (0,0), (-1,-1), 6),
                ('TOPPADDING', (0,0), (-1,-1), 6),
                ('LEFTPADDING', (0,0), (-1,-1), 10),
                ('RIGHTPADDING', (0,0), (-1,-1), 10),
            ]))
            story.append(meta_table)
            story.append(Spacer(1, 10))

            # Embedded graph image if available
            if chart_file_path and os.path.exists(chart_file_path):
                img_flowable = Image(chart_file_path, width=450, height=200)
                chart_table = Table([[img_flowable]], colWidths=[487])
                chart_table.setStyle(TableStyle([
                    ('ALIGN', (0,0), (-1,-1), 'CENTER'),
                    ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
                ]))
                story.append(Paragraph("Direct Attainment / Target Levels", section_style))
                story.append(chart_table)
                story.append(Spacer(1, 10))

            # 1. Target Levels Table (Full width)
            target_levels = course_data.get("target_levels", [])
            tier = filters.get("tier", "TIER-II")
            show_cce = any(l.get("cia_direct_percentage") is not None for l in target_levels)
            show_mte = any(l.get("mte_direct_percentage") is not None for l in target_levels) and course_data.get("mte_flag") == 1
            show_see = any(l.get("tee_direct_percentage") is not None for l in target_levels)

            left_headers = [
                Paragraph("Sl No.", th_header_center),
                Paragraph("Attainment Level Name", th_header_style),
                Paragraph("Attainment Level Value", th_header_center),
            ]
            if show_cce:
                left_headers.append(Paragraph("CCE Target %", th_header_style))
            if show_mte:
                left_headers.append(Paragraph("MTE Target %", th_header_style))
            if show_see:
                left_headers.append(Paragraph("SEE Target %", th_header_style))

            left_data = [left_headers]
            for idx, l in enumerate(target_levels):
                lvl_val = l.get("attainment_level") if tier == "TIER-I" else l.get("attainment_level_value", 0)
                lvl_name = ("Low" if lvl_val == 1 else "Medium" if lvl_val == 2 else "High") if tier == "TIER-I" else l.get("attainment_level_name", "")
                
                row_cells = [
                    Paragraph(str(idx + 1), tb_cell_center),
                    Paragraph(lvl_name, tb_cell_style),
                    Paragraph(str(lvl_val), tb_cell_center),
                ]
                
                if show_cce:
                    cce_target = l.get("dal_justification", "") if tier == "TIER-I" else f"{l.get('cia_direct_percentage', 0)}% students scoring >= {l.get('cia_target_percentage', 0)}% marks out of relevant maximum marks."
                    row_cells.append(Paragraph(cce_target, tb_cell_style))
                if show_mte:
                    mte_target = l.get("dal_justification", "") if tier == "TIER-I" else f"{l.get('mte_direct_percentage', 0)}% students scoring >= {l.get('mte_target_percentage', 0)}% marks out of relevant maximum marks."
                    row_cells.append(Paragraph(mte_target, tb_cell_style))
                if show_see:
                    see_target = (l.get("ial_justification") or l.get("dal_justification", "")) if tier == "TIER-I" else f"{l.get('tee_direct_percentage', 0)}% students scoring >= {l.get('tee_target_percentage', 0)}% marks out of relevant maximum marks."
                    row_cells.append(Paragraph(see_target, tb_cell_style))
                
                left_data.append(row_cells)

            num_targets = sum([show_cce, show_mte, show_see])
            target_width = 227.0 / (num_targets or 1)
            left_col_widths = [40, 120, 100] + [target_width] * num_targets
            left_table = Table(left_data, colWidths=left_col_widths)
            left_table.setStyle(table_style)
            story.append(left_table)
            story.append(Spacer(1, 12))

            # 2. Course Outcomes(COs) Attainment Table (Full width)
            story.append(Paragraph("Course Outcomes(COs) Attainment", section_style))
            right_data = [[
                Paragraph("Sl No.", th_header_center),
                Paragraph("Course Outcomes (COs)", th_header_center),
                Paragraph("Threshold based Attainment %", th_header_center),
                Paragraph("Attainment Level", th_header_center),
                Paragraph("Average based Attainment %", th_header_center)
            ]]
            for idx, row in enumerate(course_data.get("co_rows", [])):
                right_data.append([
                    Paragraph(str(idx + 1), tb_cell_center),
                    Paragraph(row["clo_code"], tb_cell_center),
                    Paragraph(f"{row['threshold_percent']:.2f}%", tb_cell_center),
                    Paragraph(str(row["attainment_level"] or 0), tb_cell_center),
                    Paragraph(f"{row['average_attainment']:.2f}%", tb_cell_center),
                ])
            right_table = Table(right_data, colWidths=[40, 120, 120, 90, 117], repeatRows=1)
            right_table.setStyle(table_style)
            story.append(right_table)
            story.append(Spacer(1, 10))

            # Helper for note boxes
            def add_pdf_note_box(note_text_list):
                from reportlab.platypus import KeepTogether
                note_story = []
                note_story.append(Paragraph("<b>Note</b>", ParagraphStyle(
                    'NoteHeader',
                    parent=styles['Normal'],
                    fontName='Times-Bold',
                    fontSize=9,
                    textColor=colors.black,
                    alignment=1, # Center align
                    spaceAfter=4
                )))
                note_paras = []
                for t in note_text_list:
                    t_formatted = t
                    if t.startswith("Note:"):
                        t_formatted = f"<b>Note:</b> {t[5:].strip()}"
                    elif t.startswith("For Attainment % ="):
                        t_formatted = f"<b>For Attainment % =</b> {t[18:].strip()}"
                    elif t.startswith("For Attainment based on Threshold method % ="):
                        t_formatted = f"<b>For Attainment based on Threshold method % =</b> {t[44:].strip()}"
                    elif t.startswith("For Attainment based on Weighted Average Method % ="):
                        t_formatted = f"<b>For Attainment based on Weighted Average Method % =</b> {t[51:].strip()}"
                    elif t.startswith("For Attainment based on Relative Weighted Average Method % ="):
                        t_formatted = f"<b>For Attainment based on Relative Weighted Average Method % =</b> {t[60:].strip()}"
                    note_paras.append([Paragraph(t_formatted, note_text_style)])
                
                note_table = Table(note_paras, colWidths=[487])
                note_table.setStyle(TableStyle([
                    ('VALIGN', (0,0), (-1,-1), 'TOP'),
                    ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#ffffff')),
                    ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#999999')),
                    ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cccccc')),
                    ('BOTTOMPADDING', (0,0), (-1,-1), 4),
                    ('TOPPADDING', (0,0), (-1,-1), 4),
                    ('LEFTPADDING', (0,0), (-1,-1), 8),
                    ('RIGHTPADDING', (0,0), (-1,-1), 8),
                ]))
                note_story.append(note_table)
                story.extend(note_story)
                story.append(Spacer(1, 10))

            # Note Box 1 (Course Outcomes Attainment formula note)
            note_1_lines = [
                "Note: The above bar graph depicts the overall class performance with respect to the Threshold % for individual Course Outcomes (COs). The Average based Attainment % is calculated using the below formula.",
                "For Attainment % = Average Secured Attainment Percentage of Attempted Students (includes all sections)."
            ]
            add_pdf_note_box(note_1_lines)

            # 2. CO-PO Mapping Matrix
            story.append(Paragraph("Course - Course Outcomes (COs) to Program Outcomes (POs) Attainment Matrix", section_style))
            po_mapping = course_data.get("po_mapping_rows", [])
            matrix_headers = [Paragraph("CO", th_header_center)]
            for i in range(1, 13):
                matrix_headers.append(Paragraph(f"PO{i}", th_header_center))
            matrix_data = [matrix_headers]
            for m in po_mapping:
                row_cells = [Paragraph(m.get("co_code", ""), tb_cell_center)]
                for i in range(1, 13):
                    val = m.get(f"po_{i}") if m.get(f"po_{i}") is not None else m.get(f"PO{i}")
                    val_str = str(val) if val is not None else "-"
                    row_cells.append(Paragraph(val_str, tb_cell_center))
                matrix_data.append(row_cells)
            col_widths = [51] + [36.33] * 12
            matrix_table = Table(matrix_data, colWidths=col_widths, repeatRows=1)
            matrix_table.setStyle(table_style)
            story.append(matrix_table)
            story.append(Spacer(1, 12))

            # 3. POs Attainment Table
            story.append(Paragraph("Program Outcomes POs Attainment by the Course", section_style))
            config = course_data.get("org_config_po") or {"1": True, "2": True, "3": True, "4": True}
            po_headers = [
                Paragraph("Sl No.", th_header_center),
                Paragraph("PO", th_header_style),
            ]
            method_cols_def = [
                ("2", "Threshold based Attainment %", "threshold_attainment", "threshold_level"),
                ("3", "Weighted Average Method %", "weighted_average_attainment", "weighted_level"),
                ("4", "Relative Weighted Average Method %", "relative_weighted_attainment", "relative_level"),
            ]
            active_methods = []
            for mid, label, val_key, lvl_key in method_cols_def:
                if config.get(mid):
                    active_methods.append((label, val_key, lvl_key))
                    po_headers.append(Paragraph(label, th_header_center))
                    po_headers.append(Paragraph("Attainment Level", th_header_center))
            po_table_data = [po_headers]
            for idx, row in enumerate(course_data.get("po_rows", [])):
                po_row_data = [
                    Paragraph(str(idx + 1), tb_cell_center),
                    Paragraph(row.get("po_code", ""), tb_cell_style),
                ]
                for label, val_key, lvl_key in active_methods:
                    val = row.get(val_key)
                    lvl = row.get(lvl_key)
                    val_str = f"{val:.2f}%" if val is not None else "-"
                    lvl_str = str(lvl) if lvl is not None else "-"
                    po_row_data.append(Paragraph(val_str, tb_cell_center))
                    po_row_data.append(Paragraph(lvl_str, tb_cell_center))
                po_table_data.append(po_row_data)
            num_methods = len(active_methods)
            if num_methods > 0:
                width_per_col = 400.0 / (2 * num_methods)
                col_widths = [37, 50] + [width_per_col] * (2 * num_methods)
            else:
                col_widths = [487]
            po_table = Table(po_table_data, colWidths=col_widths, repeatRows=1)
            po_table.setStyle(table_style)
            story.append(po_table)
            story.append(Spacer(1, 12))

            # 4. Map Level Weightage
            story.append(Paragraph("Map Level Weightage", section_style))
            mw_headers = [
                Paragraph("Sl No.", th_header_center),
                Paragraph("Map Level Name", th_header_style),
                Paragraph("Value", th_header_style),
                Paragraph("Map Level Weightage %", th_header_center)
            ]
            mw_table_data = [mw_headers]
            for idx, row in enumerate(course_data.get("map_level_weightage", [])):
                mw_table_data.append([
                    Paragraph(str(idx + 1), tb_cell_center),
                    Paragraph(row.get("map_level_name", ""), tb_cell_style),
                    Paragraph(str(row.get("map_level") if row.get("map_level") is not None else ""), tb_cell_style),
                    Paragraph(f"{row.get('map_level_weightage', 0)}%", tb_cell_center),
                ])
            mw_table = Table(mw_table_data, colWidths=[40, 150, 150, 147], repeatRows=1)
            mw_table.setStyle(table_style)
            story.append(mw_table)
            story.append(Spacer(1, 12))

            # Note Box 2 (Threshold & Weighted Average formulas)
            note_2_lines = [
                "Note: The above bar graph depicts the overall class performance with respect to the Threshold % for individual Program Outcomes (POs). The Attainment % for respective columns is calculated using the below formula.",
                "For Attainment based on Threshold method % = Average of all the Course Outcomes(COs) Threshold based Attainment % mapped to the respective Program Outcome((PO)). (as per the COs to (POs) mapping matrix).",
                "For Attainment based on Weighted Average Method % = Average of all the Course Outcomes(COs) Attainment % (Map Level Weighted Attainment %) mapped to the respective Program Outcome(PO). (as per the COs to POs mapping matrix)."
            ]
            add_pdf_note_box(note_2_lines)

            # Note Box 3 (Relative Weighted Average formula)
            note_3_lines = [
                "For Attainment based on Relative Weighted Average Method % = Sum of all the Course Outcomes(COs) Attainment % (Map Level Weighted * Mapped Value) / Sum of all Mapped Value of the respective Program Outcome((PO)). (as per the COs to (POs) mapping matrix)."
            ]
            add_pdf_note_box(note_3_lines)

            # Warnings if any
            if course_data.get("warnings"):
                story.append(Spacer(1, 12))
                story.append(Paragraph("Warnings", section_style))
                for w in course_data.get("warnings", []):
                    story.append(Paragraph(f"- {w}", note_text_style))

        # Build Document
        doc.build(
            story,
            canvasmaker=make_numbered_canvas(
                meta["org_name"],
                meta["dept_name"],
                meta["pgm_title"],
                meta["logo_path"]
            )
        )
        return buf

    # ============================================================
    # WORD GENERATION (python-docx)
    # ============================================================
    def _generate_docx(
        self,
        tab_name: str,
        filters: Dict[str, Any],
        meta: Dict[str, Any],
        chart_file_path: Optional[str],
        org_id: Optional[int],
    ) -> io.BytesIO:
        from docx import Document
        from docx.shared import Inches, Pt, RGBColor
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        from docx.enum.table import WD_TABLE_ALIGNMENT
        from docx.oxml import OxmlElement
        from docx.oxml.ns import qn

        def add_docx_heading(doc_ref, text, level=2):
            p = doc_ref.add_heading(level=level)
            p.text = ""  # Clear default text/runs
            p.paragraph_format.keep_with_next = True
            if level == 2:
                p.paragraph_format.space_before = Pt(14)
                p.paragraph_format.space_after = Pt(6)
            run = p.add_run(text)
            rPr = run._r.get_or_add_rPr()
            rFonts = rPr.get_or_add_rFonts()
            rFonts.set(qn('w:ascii'), 'Times New Roman')
            rFonts.set(qn('w:hAnsi'), 'Times New Roman')
            run.font.name = 'Times New Roman'
            run.font.bold = True
            if level == 1:
                run.font.size = Pt(14)
                run.font.color.rgb = RGBColor(194, 39, 45)
            else:
                run.font.size = Pt(11)
                run.font.color.rgb = RGBColor(31, 78, 91)
            return p

        def set_cell_borders(cell, top=None, bottom=None, left=None, right=None):
            tc = cell._tc
            tcPr = tc.get_or_add_tcPr()
            existing_borders = tcPr.first_child_found_in("w:tcBorders")
            if existing_borders is not None:
                tcPr.remove(existing_borders)
            tcBorders = OxmlElement('w:tcBorders')
            borders = {'top': top, 'bottom': bottom, 'left': left, 'right': right}
            for name, val in borders.items():
                b = OxmlElement(f'w:{name}')
                if val:
                    b.set(qn('w:val'), val.get('val', 'single'))
                    b.set(qn('w:sz'), str(val.get('sz', 4)))
                    b.set(qn('w:color'), val.get('color', 'auto'))
                else:
                    b.set(qn('w:val'), 'nil')
                tcBorders.append(b)
            tcPr.append(tcBorders)

        def style_docx_table(table, col_widths):
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            # Set widths for header
            for i, w in enumerate(col_widths):
                table.rows[0].cells[i].width = w
            
            for cell in table.rows[0].cells:
                set_cell_borders(
                    cell, 
                    top={'val': 'single', 'sz': 8, 'color': '000000'}, 
                    bottom={'val': 'single', 'sz': 8, 'color': '000000'}
                )
                shading = OxmlElement('w:shd')
                shading.set(qn('w:val'), 'clear')
                shading.set(qn('w:color'), 'auto')
                shading.set(qn('w:fill'), 'F9FAFB')
                cell._tc.get_or_add_tcPr().append(shading)
                for p in cell.paragraphs:
                    p.paragraph_format.space_before = Pt(4)
                    p.paragraph_format.space_after = Pt(4)
                    for run in p.runs:
                        run.font.name = 'Times New Roman'
                        run.font.bold = True
                        run.font.color.rgb = RGBColor(0, 0, 0)
            
            for r_idx in range(1, len(table.rows)):
                row = table.rows[r_idx]
                for i, w in enumerate(col_widths):
                    row.cells[i].width = w
                for cell in row.cells:
                    # Apply thin border grid
                    set_cell_borders(
                        cell, 
                        top={'val': 'single', 'sz': 4, 'color': 'DDDDDD'},
                        bottom={'val': 'single', 'sz': 4, 'color': 'DDDDDD'},
                        left={'val': 'single', 'sz': 4, 'color': 'DDDDDD'},
                        right={'val': 'single', 'sz': 4, 'color': 'DDDDDD'}
                    )
                    # For last row, apply black bottom border
                    if r_idx == len(table.rows) - 1:
                        set_cell_borders(
                            cell,
                            top={'val': 'single', 'sz': 4, 'color': 'DDDDDD'},
                            bottom={'val': 'single', 'sz': 8, 'color': '000000'},
                            left={'val': 'single', 'sz': 4, 'color': 'DDDDDD'},
                            right={'val': 'single', 'sz': 4, 'color': 'DDDDDD'}
                        )
                    for p in cell.paragraphs:
                        p.paragraph_format.space_before = Pt(4)
                        p.paragraph_format.space_after = Pt(4)
                        for run in p.runs:
                            run.font.name = 'Times New Roman'
                            run.font.color.rgb = RGBColor(0, 0, 0)

        def add_page_number(run):
            fldChar1 = OxmlElement('w:fldChar')
            fldChar1.set(qn('w:fldCharType'), 'begin')
            instrText = OxmlElement('w:instrText')
            instrText.set(qn('xml:space'), 'preserve')
            instrText.text = "PAGE"
            fldChar2 = OxmlElement('w:fldChar')
            fldChar2.set(qn('w:fldCharType'), 'separate')
            fldChar3 = OxmlElement('w:fldChar')
            fldChar3.set(qn('w:fldCharType'), 'end')
            r = run._r
            r.append(fldChar1)
            r.append(instrText)
            r.append(fldChar2)
            r.append(fldChar3)

        doc = Document()
        logo_path = meta.get("logo_path")
        
        # Setup Page Margins
        for s in doc.sections:
            s.top_margin = Inches(0.75)
            s.bottom_margin = Inches(0.75)
            s.left_margin = Inches(0.75)
            s.right_margin = Inches(0.75)

        # Setup Normal Styles
        style = doc.styles['Normal']
        font = style.font
        font.name = 'Times New Roman'
        font.size = Pt(10)
        font.color.rgb = RGBColor(0, 0, 0)

        for lvl in [1, 2, 3]:
            try:
                h_style = doc.styles[f'Heading {lvl}']
            except KeyError:
                h_style = None
            if h_style:
                h_font = h_style.font
                h_font.name = 'Times New Roman'
                h_font.color.rgb = RGBColor(31, 78, 91)  # Steel Blue
                h_font.bold = True
                if lvl == 1:
                    h_font.size = Pt(14)
                elif lvl == 2:
                    h_font.size = Pt(11)
                    h_style.paragraph_format.space_before = Pt(14)
                    h_style.paragraph_format.space_after = Pt(6)

        # Repeating Header Configuration
        section = doc.sections[0]
        header = section.header
        
        # Setup a table inside header to allow borders and logo
        header_tbl = header.add_table(rows=1, cols=2, width=Inches(7.0))
        header_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        
        # Left cell (logo) and right cell (text) bottom borders
        set_cell_borders(header_tbl.cell(0, 0), bottom={'val': 'single', 'sz': 8, 'color': '000000'})
        set_cell_borders(header_tbl.cell(0, 1), bottom={'val': 'single', 'sz': 8, 'color': '000000'})
        
        header_tbl.rows[0].cells[0].width = Inches(0.8)
        header_tbl.rows[0].cells[1].width = Inches(6.2)
        
        if logo_path and os.path.exists(logo_path):
            logo_para = header_tbl.cell(0, 0).paragraphs[0]
            logo_para.alignment = WD_ALIGN_PARAGRAPH.LEFT
            run_logo = logo_para.add_run()
            run_logo.add_picture(logo_path, width=Inches(0.6), height=Inches(0.6))
            
        txt_para = header_tbl.cell(0, 1).paragraphs[0]
        txt_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        txt_para.paragraph_format.space_before = Pt(4)
        txt_para.paragraph_format.space_after = Pt(4)
        
        # Line 1: Organization name
        h_run = txt_para.add_run(meta["org_name"] or "Institution")
        h_run.bold = True
        h_run.font.name = 'Times New Roman'
        h_run.font.size = Pt(11)
        
        # Line 2: Department name
        if meta["dept_name"]:
            txt_para.add_run("\n")
            dept_run = txt_para.add_run(meta["dept_name"])
            dept_run.font.name = 'Times New Roman'
            dept_run.font.size = Pt(9.5)
            
        # Line 3: Program title
        if meta["pgm_title"]:
            txt_para.add_run("\n")
            pgm_run = txt_para.add_run(meta["pgm_title"])
            pgm_run.font.name = 'Times New Roman'
            pgm_run.font.size = Pt(9.5)

        # Repeating Footer Configuration
        footer = section.footer
        footer_tbl = footer.add_table(rows=1, cols=3, width=Inches(7.0))
        footer_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        footer_tbl.rows[0].cells[0].width = Inches(2.5)
        footer_tbl.rows[0].cells[1].width = Inches(2.0)
        footer_tbl.rows[0].cells[2].width = Inches(2.5)
        
        f_cell_left = footer_tbl.cell(0, 0)
        f_cell_center = footer_tbl.cell(0, 1)
        f_cell_right = footer_tbl.cell(0, 2)
        
        # Thin gray line above footer
        set_cell_borders(f_cell_left, top={'val': 'single', 'sz': 4, 'color': '999999'})
        set_cell_borders(f_cell_center, top={'val': 'single', 'sz': 4, 'color': '999999'})
        set_cell_borders(f_cell_right, top={'val': 'single', 'sz': 4, 'color': '999999'})
        
        # Center footer paragraph: "Powered by www.ioncudos.com"
        f_p_center = f_cell_center.paragraphs[0]
        f_p_center.alignment = WD_ALIGN_PARAGRAPH.CENTER
        f_p_center.paragraph_format.space_before = Pt(4)
        fl_run = f_p_center.add_run("Powered by www.ioncudos.com")
        fl_run.font.name = 'Times New Roman'
        fl_run.font.size = Pt(8.5)
        
        # Right footer paragraph: dynamic Page number
        f_p_right = f_cell_right.paragraphs[0]
        f_p_right.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        f_p_right.paragraph_format.space_before = Pt(4)
        fr_run1 = f_p_right.add_run()
        fr_run1.font.name = 'Times New Roman'
        fr_run1.font.size = Pt(8.5)
        add_page_number(fr_run1)

        # Title Block
        p_title = doc.add_paragraph()
        p_title.paragraph_format.space_before = Pt(8)
        p_title.paragraph_format.space_after = Pt(12)
        title_text = "First Year Course Outcomes (COs) Attainment"
        r_title = p_title.add_run(title_text)
        r_title.bold = True
        r_title.font.name = 'Times New Roman'
        r_title.font.size = Pt(13)
        r_title.font.color.rgb = RGBColor(194, 39, 45)  # Dark Red
        p_title.alignment = WD_ALIGN_PARAGRAPH.LEFT

        # Metadata Table Block (3x2 Table grid layout matching the PDF)
        meta_tbl = doc.add_table(rows=3, cols=2)
        meta_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        
        for r_idx in range(3):
            meta_tbl.rows[r_idx].cells[0].width = Inches(3.5)
            meta_tbl.rows[r_idx].cells[1].width = Inches(3.5)
            
        def fill_meta_cell(cell, label, val):
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.left_indent = Pt(6)
            p.paragraph_format.right_indent = Pt(6)
            
            r_lbl = p.add_run(label + " ")
            r_lbl.bold = True
            r_lbl.font.name = 'Times New Roman'
            r_lbl.font.size = Pt(9)
            r_lbl.font.color.rgb = RGBColor(0, 0, 0)
            
            r_val = p.add_run(val)
            r_val.font.name = 'Times New Roman'
            r_val.font.size = Pt(9)
            r_val.font.color.rgb = RGBColor(0, 0, 0)
            
            set_cell_borders(
                cell,
                top={'val': 'single', 'sz': 4, 'color': 'cccccc'},
                bottom={'val': 'single', 'sz': 4, 'color': 'cccccc'},
                left={'val': 'single', 'sz': 4, 'color': 'cccccc'},
                right={'val': 'single', 'sz': 4, 'color': 'cccccc'}
            )
            # Add light gray background
            shading = OxmlElement('w:shd')
            shading.set(qn('w:val'), 'clear')
            shading.set(qn('w:color'), 'auto')
            shading.set(qn('w:fill'), 'F9FAFB')
            cell._tc.get_or_add_tcPr().append(shading)

        if tab_name == "direct_attainment":
            fill_meta_cell(meta_tbl.cell(0, 0), "Curriculum:", meta["curriculum_name"])
            fill_meta_cell(meta_tbl.cell(0, 1), "Term:", meta["term_name"])
            fill_meta_cell(meta_tbl.cell(1, 0), "Course:", meta["course_name"])
            fill_meta_cell(meta_tbl.cell(1, 1), "Section:", meta["section_name"])
            fill_meta_cell(meta_tbl.cell(2, 0), "CCE Occasion:", meta["occasion_names"])
            fill_meta_cell(meta_tbl.cell(2, 1), "Student Department:", meta["dept_names"])
        else:
            types_str = ", ".join([t.value if hasattr(t, 'value') else t for t in filters.get("type_values", [])]) or "All Types"
            fill_meta_cell(meta_tbl.cell(0, 0), "Curriculum:", meta["curriculum_name"])
            fill_meta_cell(meta_tbl.cell(0, 1), "Term:", meta["term_name"])
            fill_meta_cell(meta_tbl.cell(1, 0), "Course:", meta["course_name"])
            fill_meta_cell(meta_tbl.cell(1, 1), "Assessment Types:", types_str)
            fill_meta_cell(meta_tbl.cell(2, 0), "Department:", meta["dept_names"])
            fill_meta_cell(meta_tbl.cell(2, 1), "", "")



        add_docx_heading(doc, "Direct Attainment / Target Levels", level=2)

        # Insert Graph Image
        if chart_file_path and os.path.exists(chart_file_path):
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.space_after = Pt(12)
            p_img.add_run().add_picture(chart_file_path, width=Inches(6.0))

        if tab_name == "direct_attainment":
            levels = self.attainment_service.master_repo.get_attainment_levels_for_course(
                filters.get("crclm_id"), filters.get("term_id"), filters.get("course_id")
            )
            
            levels_table = doc.add_table(rows=1, cols=4)
            hdr_cells = levels_table.rows[0].cells
            hdr_cells[0].text = "Sl No."
            hdr_cells[1].text = "Attainment Level Name"
            hdr_cells[2].text = "Attainment Level Value"
            hdr_cells[3].text = "Target Text"
            
            if levels:
                for idx, lvl in enumerate(levels):
                    row_cells = levels_table.add_row().cells
                    row_cells[0].text = str(idx + 1)
                    row_cells[1].text = lvl["attainment_level_name_alias"] or lvl["attainment_level_name"]
                    row_cells[2].text = str(lvl["attainment_level_value"])
                    row_cells[3].text = f"{lvl['cia_direct_percentage']}% students scoring {lvl['conditional_opr']} {lvl['cia_target_percentage']}% marks out of relevant maximum marks."
            else:
                static_levels = [
                    {"level_name": "Zero", "level_value": 0, "target_text": "0% students scoring >= 50% marks"},
                    {"level_name": "Low", "level_value": 1, "target_text": "50% students scoring >= 50% marks"},
                    {"level_name": "Medium", "level_value": 2, "target_text": "60% students scoring >= 50% marks"},
                    {"level_name": "High", "level_value": 3, "target_text": "70% students scoring >= 50% marks"},
                ]
                for idx, lvl in enumerate(static_levels):
                    row_cells = levels_table.add_row().cells
                    row_cells[0].text = str(idx + 1)
                    row_cells[1].text = lvl["level_name"]
                    row_cells[2].text = str(lvl["level_value"])
                    row_cells[3].text = lvl["target_text"]
                    
            style_docx_table(levels_table, [Inches(0.6), Inches(1.8), Inches(1.4), Inches(3.2)])

            # CO Attainment
            add_docx_heading(doc, "Course Outcomes(COs) Attainment", level=2)
            direct_data = self.attainment_service.get_direct_attainment(
                crclm_id=filters.get("crclm_id"),
                term_id=filters.get("term_id"),
                course_id=filters.get("course_id"),
                section_id=filters.get("section_id"),
                occasion_ids=filters.get("occasion_ids", []),
                department_ids=filters.get("department_ids", []),
                occasion_not_selected=filters.get("occasion_not_selected", 1),
                org_id=org_id,
                tier=filters.get("tier", "TIER-II"),
            )
            
            calc_table = doc.add_table(rows=1, cols=5)
            hdr_cells = calc_table.rows[0].cells
            hdr_cells[0].text = "Sl No."
            hdr_cells[1].text = "CO Code"
            hdr_cells[2].text = "Threshold based Attainment %"
            hdr_cells[3].text = "Attainment Level"
            hdr_cells[4].text = "Average based Attainment %"
            
            for idx, row in enumerate(direct_data.get("rows", [])):
                row_cells = calc_table.add_row().cells
                row_cells[0].text = str(idx + 1)
                row_cells[1].text = row["clo_code"]
                row_cells[2].text = f"{row['threshold_percent']:.2f}%"
                row_cells[3].text = str(row["attainment_level"] or 0)
                row_cells[4].text = f"{row['average_attainment']:.2f}%"
                
            style_docx_table(calc_table, [Inches(0.6), Inches(1.5), Inches(1.8), Inches(1.3), Inches(1.8)])

            # Summary (split on separate lines)
            rows = direct_data.get("rows", [])
            avg_list = [r.get("average_attainment") or 0.0 for r in rows if r.get("average_attainment") is not None]
            actual_val = sum(avg_list) / len(avg_list) if avg_list else 0.0
            weighted_val = actual_val * meta.get("cia_weightage", 50) / 100.0
            
            p_sum = doc.add_paragraph()
            p_sum.paragraph_format.space_before = Pt(8)
            p_sum.paragraph_format.space_after = Pt(2)
            r_sum = p_sum.add_run(f"Actual Course Attainment: {actual_val:.2f}%")
            r_sum.bold = True
            
            p_sum2 = doc.add_paragraph()
            p_sum2.paragraph_format.space_before = Pt(2)
            p_sum2.paragraph_format.space_after = Pt(12)
            r_sum2 = p_sum2.add_run(f"Course Attainment After Weightage: {weighted_val:.2f}%")
            r_sum2.bold = True
            
            # Note Box Table
            note_tbl = doc.add_table(rows=2, cols=1)
            note_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
            
            for r in note_tbl.rows:
                r.cells[0].width = Inches(7.0)
                
            cell_hdr = note_tbl.cell(0, 0)
            p_hdr = cell_hdr.paragraphs[0]
            p_hdr.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_hdr.paragraph_format.space_before = Pt(4)
            p_hdr.paragraph_format.space_after = Pt(4)
            r_hdr = p_hdr.add_run("Note")
            r_hdr.bold = True
            r_hdr.font.name = 'Times New Roman'
            r_hdr.font.size = Pt(9.5)
            
            shading_hdr = OxmlElement('w:shd')
            shading_hdr.set(qn('w:val'), 'clear')
            shading_hdr.set(qn('w:color'), 'auto')
            shading_hdr.set(qn('w:fill'), 'F3F4F6')
            cell_hdr._tc.get_or_add_tcPr().append(shading_hdr)
            
            cell_cnt = note_tbl.cell(1, 0)
            p_cnt = cell_cnt.paragraphs[0]
            p_cnt.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p_cnt.paragraph_format.space_before = Pt(4)
            p_cnt.paragraph_format.space_after = Pt(4)
            p_cnt.paragraph_format.left_indent = Pt(6)
            p_cnt.paragraph_format.right_indent = Pt(6)
            
            r_cnt = p_cnt.add_run(
                "The above bar graph depicts the overall class performance with respect to the "
                "Threshold % for individual Course Outcomes (COs). The Average based Attainment % "
                "is calculated using the below formula.\n\n"
            )
            r_cnt.font.name = 'Times New Roman'
            r_cnt.font.size = Pt(9)
            
            r_cnt2 = p_cnt.add_run("For Attainment % = Average Secured Attainment Percentage of Attempted Students .")
            r_cnt2.bold = True
            r_cnt2.font.name = 'Times New Roman'
            r_cnt2.font.size = Pt(9)
            
            set_cell_borders(
                cell_hdr,
                top={'val': 'single', 'sz': 4, 'color': 'CCCCCC'},
                bottom={'val': 'single', 'sz': 4, 'color': 'CCCCCC'},
                left={'val': 'single', 'sz': 4, 'color': 'CCCCCC'},
                right={'val': 'single', 'sz': 4, 'color': 'CCCCCC'}
            )
            set_cell_borders(
                cell_cnt,
                top={'val': 'single', 'sz': 4, 'color': 'CCCCCC'},
                bottom={'val': 'single', 'sz': 4, 'color': 'CCCCCC'},
                left={'val': 'single', 'sz': 4, 'color': 'CCCCCC'},
                right={'val': 'single', 'sz': 4, 'color': 'CCCCCC'}
            )



            # Student Details Table
            add_docx_heading(doc, "Student Details", level=2)
            student_table = doc.add_table(rows=1, cols=5)
            hdr_cells = student_table.rows[0].cells
            hdr_cells[0].text = "Sl No."
            hdr_cells[1].text = "Department"
            hdr_cells[2].text = "Student PNR/USN"
            hdr_cells[3].text = "Student Name"
            hdr_cells[4].text = "Email"
            
            for idx, student in enumerate(direct_data.get("students", [])):
                row_cells = student_table.add_row().cells
                row_cells[0].text = str(idx + 1)
                row_cells[1].text = student.get("department", "")
                row_cells[2].text = student.get("usn", "")
                row_cells[3].text = student.get("student_name", "")
                row_cells[4].text = student.get("email", "")
                
            style_docx_table(student_table, [Inches(0.6), Inches(1.3), Inches(1.5), Inches(2.0), Inches(1.6)])

            # Warnings if any
            if direct_data.get("warnings"):
                add_docx_heading(doc, "Warnings", level=2)
                for w in direct_data.get("warnings", []):
                    doc.add_paragraph(f"- {w}")

        else:
            # Course Attainment (Course Tab)
            course_data = self.attainment_service.get_course_attainment(
                crclm_id=filters.get("crclm_id"),
                term_id=filters.get("term_id"),
                course_id=filters.get("course_id"),
                type_values=filters.get("type_values", []),
                type_not_selected=filters.get("type_not_selected", 1),
                department_ids=filters.get("department_ids", []),
                org_id=org_id,
                tier=filters.get("tier", "TIER-II"),
            )

            # Helper to add Note boxes in DOCX
            def add_docx_note_box(doc_ref, note_text_list):
                p_hdr = doc_ref.add_paragraph()
                p_hdr.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_hdr.paragraph_format.space_before = Pt(8)
                p_hdr.paragraph_format.space_after = Pt(2)
                run_hdr = p_hdr.add_run("Note")
                run_hdr.bold = True
                run_hdr.font.name = 'Times New Roman'
                run_hdr.font.size = Pt(9.5)
                
                tbl = doc_ref.add_table(rows=1, cols=1)
                tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
                tbl.rows[0].cells[0].width = Inches(7.0)
                cell = tbl.cell(0, 0)
                set_cell_borders(cell, top={'val': 'single', 'sz': 4, 'color': '999999'},
                                       bottom={'val': 'single', 'sz': 4, 'color': '999999'},
                                       left={'val': 'single', 'sz': 4, 'color': '999999'},
                                       right={'val': 'single', 'sz': 4, 'color': '999999'})
                
                c_p = cell.paragraphs[0]
                c_p.paragraph_format.space_before = Pt(4)
                c_p.paragraph_format.space_after = Pt(4)
                c_p.paragraph_format.left_indent = Pt(6)
                c_p.paragraph_format.right_indent = Pt(6)
                
                for idx, t in enumerate(note_text_list):
                    if idx > 0:
                        c_p = cell.add_paragraph()
                        c_p.paragraph_format.space_before = Pt(4)
                        c_p.paragraph_format.space_after = Pt(4)
                        c_p.paragraph_format.left_indent = Pt(6)
                        c_p.paragraph_format.right_indent = Pt(6)
                    
                    t_formatted = t
                    prefix = ""
                    body_t = t
                    if t.startswith("Note:"):
                        prefix = "Note:"
                        body_t = t[5:].strip()
                    elif t.startswith("For Attainment % ="):
                        prefix = "For Attainment % ="
                        body_t = t[18:].strip()
                    elif t.startswith("For Attainment based on Threshold method % ="):
                        prefix = "For Attainment based on Threshold method % ="
                        body_t = t[44:].strip()
                    elif t.startswith("For Attainment based on Weighted Average Method % ="):
                        prefix = "For Attainment based on Weighted Average Method % ="
                        body_t = t[51:].strip()
                    elif t.startswith("For Attainment based on Relative Weighted Average Method % ="):
                        prefix = "For Attainment based on Relative Weighted Average Method % ="
                        body_t = t[60:].strip()
                    
                    if prefix:
                        p_run = c_p.add_run(prefix)
                        p_run.bold = True
                        p_run.font.name = 'Times New Roman'
                        p_run.font.size = Pt(8.5)
                        
                        b_run = c_p.add_run(" " + body_t)
                        b_run.font.name = 'Times New Roman'
                        b_run.font.size = Pt(8.5)
                    else:
                        r = c_p.add_run(t)
                        r.font.name = 'Times New Roman'
                        r.font.size = Pt(8.5)
                


            # 1. Target Levels Table (Full width)
            target_levels = course_data.get("target_levels", [])
            tier = filters.get("tier", "TIER-II")
            show_cce = any(l.get("cia_direct_percentage") is not None for l in target_levels)
            show_mte = any(l.get("mte_direct_percentage") is not None for l in target_levels) and course_data.get("mte_flag") == 1
            show_see = any(l.get("tee_direct_percentage") is not None for l in target_levels)

            left_hdrs = ["Sl No.", "Attainment Level Name", "Attainment Level Value"]
            if show_cce:
                left_hdrs.append("CCE Target %")
            if show_mte:
                left_hdrs.append("MTE Target %")
            if show_see:
                left_hdrs.append("SEE Target %")

            left_tbl = doc.add_table(rows=1, cols=len(left_hdrs))
            hdr_left = left_tbl.rows[0].cells
            for idx, h in enumerate(left_hdrs):
                hdr_left[idx].text = h

            for idx, l in enumerate(target_levels):
                row_cells = left_tbl.add_row().cells
                row_cells[0].text = str(idx + 1)
                lvl_val = l.get("attainment_level") if tier == "TIER-I" else l.get("attainment_level_value", 0)
                lvl_name = ("Low" if lvl_val == 1 else "Medium" if lvl_val == 2 else "High") if tier == "TIER-I" else l.get("attainment_level_name", "")
                row_cells[1].text = lvl_name
                row_cells[2].text = str(lvl_val)

                c_idx = 3
                if show_cce:
                    cce_target = l.get("dal_justification", "") if tier == "TIER-I" else f"{l.get('cia_direct_percentage', 0)}% students scoring >= {l.get('cia_target_percentage', 0)}% marks out of relevant maximum marks."
                    row_cells[c_idx].text = cce_target
                    c_idx += 1
                if show_mte:
                    mte_target = l.get("dal_justification", "") if tier == "TIER-I" else f"{l.get('mte_direct_percentage', 0)}% students scoring >= {l.get('mte_target_percentage', 0)}% marks out of relevant maximum marks."
                    row_cells[c_idx].text = mte_target
                    c_idx += 1
                if show_see:
                    see_target = (l.get("ial_justification") or l.get("dal_justification", "")) if tier == "TIER-I" else f"{l.get('tee_direct_percentage', 0)}% students scoring >= {l.get('tee_target_percentage', 0)}% marks out of relevant maximum marks."
                    row_cells[c_idx].text = see_target
            
            num_targets = sum([show_cce, show_mte, show_see])
            t_width = 3.6 / (num_targets or 1)
            style_docx_table(left_tbl, [Inches(0.6), Inches(1.5), Inches(1.3)] + [Inches(t_width)] * num_targets)

            # 2. Course Outcomes(COs) Attainment Table (Full width)
            add_docx_heading(doc, "Course Outcomes(COs) Attainment", level=2)
            right_tbl = doc.add_table(rows=1, cols=5)
            hdr_right = right_tbl.rows[0].cells
            hdr_right[0].text = "Sl No."
            hdr_right[1].text = "Course Outcomes (COs)"
            hdr_right[2].text = "Threshold based Attainment %"
            hdr_right[3].text = "Attainment Level"
            hdr_right[4].text = "Average based Attainment %"

            for idx, row in enumerate(course_data.get("co_rows", [])):
                row_cells = right_tbl.add_row().cells
                row_cells[0].text = str(idx + 1)
                row_cells[1].text = row["clo_code"]
                row_cells[2].text = f"{row['threshold_percent']:.2f}%"
                row_cells[3].text = str(row["attainment_level"] or 0)
                row_cells[4].text = f"{row['average_attainment']:.2f}%"
            style_docx_table(right_tbl, [Inches(0.6), Inches(1.5), Inches(1.8), Inches(1.3), Inches(1.8)])

            # Note Box 1 (Course Outcomes Attainment formula note)
            note_1_lines = [
                "Note: The above bar graph depicts the overall class performance with respect to the Threshold % for individual Course Outcomes (COs). The Average based Attainment % is calculated using the below formula.",
                "For Attainment % = Average Secured Attainment Percentage of Attempted Students (includes all sections)."
            ]
            add_docx_note_box(doc, note_1_lines)

            # 2. CO-PO Attainment Matrix
            add_docx_heading(doc, "Course - Course Outcomes (COs) to Program Outcomes (POs) Attainment Matrix", level=2)
            po_mapping = course_data.get("po_mapping_rows", [])
            matrix_table = doc.add_table(rows=1, cols=13)
            hdr_cells = matrix_table.rows[0].cells
            hdr_cells[0].text = "CO"
            for i in range(1, 13):
                hdr_cells[i].text = f"PO{i}"
            for m in po_mapping:
                row_cells = matrix_table.add_row().cells
                row_cells[0].text = m.get("co_code", "")
                for i in range(1, 13):
                    val = m.get(f"po_{i}") if m.get(f"po_{i}") is not None else m.get(f"PO{i}")
                    val_str = str(val) if val is not None else "-"
                    row_cells[i].text = val_str
            style_docx_table(matrix_table, [Inches(0.8)] + [Inches(0.51)] * 12)

            # 3. PO Attainment Table
            add_docx_heading(doc, "Program Outcomes POs Attainment by the Course", level=2)
            config = course_data.get("org_config_po") or {"1": True, "2": True, "3": True, "4": True}
            method_cols_def = [
                ("2", "Threshold based Attainment %", "threshold_attainment", "threshold_level"),
                ("3", "Weighted Average Method %", "weighted_average_attainment", "weighted_level"),
                ("4", "Relative Weighted Average Method %", "relative_weighted_attainment", "relative_level"),
            ]
            active_methods = []
            for mid, label, val_key, lvl_key in method_cols_def:
                if config.get(mid):
                    active_methods.append((label, val_key, lvl_key))
            num_methods = len(active_methods)
            po_table = doc.add_table(rows=1, cols=2 + 2 * num_methods)
            hdr_cells = po_table.rows[0].cells
            hdr_cells[0].text = "Sl No."
            hdr_cells[1].text = "PO"
            col_idx = 2
            for label, val_key, lvl_key in active_methods:
                hdr_cells[col_idx].text = label
                hdr_cells[col_idx + 1].text = "Attainment Level"
                col_idx += 2
            for idx, row in enumerate(course_data.get("po_rows", [])):
                row_cells = po_table.add_row().cells
                row_cells[0].text = str(idx + 1)
                row_cells[1].text = row.get("po_code", "")
                c_idx = 2
                for label, val_key, lvl_key in active_methods:
                    val = row.get(val_key)
                    lvl = row.get(lvl_key)
                    row_cells[c_idx].text = f"{val:.2f}%" if val is not None else "-"
                    row_cells[c_idx + 1].text = str(lvl) if lvl is not None else "-"
                    c_idx += 2
            if num_methods > 0:
                width_per_col = 5.4 / (2 * num_methods)
                col_widths = [Inches(0.6), Inches(1.0)] + [Inches(width_per_col)] * (2 * num_methods)
            else:
                col_widths = [Inches(7.0)]
            style_docx_table(po_table, col_widths)

            # 4. Map Level Weightage
            add_docx_heading(doc, "Map Level Weightage", level=2)
            mw_table = doc.add_table(rows=1, cols=4)
            hdr_cells = mw_table.rows[0].cells
            hdr_cells[0].text = "Sl No."
            hdr_cells[1].text = "Map Level Name"
            hdr_cells[2].text = "Value"
            hdr_cells[3].text = "Map Level Weightage %"
            for idx, row in enumerate(course_data.get("map_level_weightage", [])):
                row_cells = mw_table.add_row().cells
                row_cells[0].text = str(idx + 1)
                row_cells[1].text = row.get("map_level_name", "")
                row_cells[2].text = str(row.get("map_level") if row.get("map_level") is not None else "")
                row_cells[3].text = f"{row.get('map_level_weightage', 0)}%"
            style_docx_table(mw_table, [Inches(0.6), Inches(2.2), Inches(2.2), Inches(2.0)])

            # Note Box 2 (Threshold & Weighted Average formulas)
            note_2_lines = [
                "Note: The above bar graph depicts the overall class performance with respect to the Threshold % for individual Program Outcomes (POs). The Attainment % for respective columns is calculated using the below formula.",
                "For Attainment based on Threshold method % = Average of all the Course Outcomes(COs) Threshold based Attainment % mapped to the respective Program Outcome((PO)). (as per the COs to (POs) mapping matrix).",
                "For Attainment based on Weighted Average Method % = Average of all the Course Outcomes(COs) Attainment % (Map Level Weighted Attainment %) mapped to the respective Program Outcome(PO). (as per the COs to POs mapping matrix)."
            ]
            add_docx_note_box(doc, note_2_lines)

            # Note Box 3 (Relative Weighted Average formula)
            note_3_lines = [
                "For Attainment based on Relative Weighted Average Method % = Sum of all the Course Outcomes(COs) Attainment % (Map Level Weighted * Mapped Value) / Sum of all Mapped Value of the respective Program Outcome((PO)). (as per the COs to (POs) mapping matrix)."
            ]
            add_docx_note_box(doc, note_3_lines)

            # Warnings if any
            if course_data.get("warnings"):
                add_docx_heading(doc, "Warnings", level=2)
                for w in course_data.get("warnings", []):
                    doc.add_paragraph(f"- {w}")

        buf = io.BytesIO()
        doc.save(buf)
        return buf