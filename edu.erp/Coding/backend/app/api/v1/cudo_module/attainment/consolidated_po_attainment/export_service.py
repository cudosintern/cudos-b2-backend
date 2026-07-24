import os
import tempfile
import base64
import io
from typing import Dict, Any, Optional, List
from fastapi import HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import text

# Import database models
from app.db.models import (
    IEMSAcademicBatch,
    IEMSemester,
    IEMOrganisation,
    IEMProgram,
    IEMSDepartment,
)

class ConsolidatedPOExportService:
    """Service for generating PDF/DOCX exports for Consolidated PO Attainment."""

    def __init__(self, db: Session):
        self.db = db

    def calculate_dynamic_col_widths(
        self,
        headers: List[str],
        rows: List[List[str]],
        available_width: float,
        is_docx: bool = False
    ) -> List[Any]:
        from reportlab.pdfbase.pdfmetrics import stringWidth
        import re

        def strip_html(text: str) -> str:
            if not text:
                return ""
            return re.sub(r'<[^>]+>', '', str(text))

        num_cols = len(headers)
        padding = 12.0  # leftPadding = 6, rightPadding = 6 => total 12 points

        min_widths = [0.0] * num_cols
        max_widths = [0.0] * num_cols

        # 1. Process headers
        for j in range(num_cols):
            h_text = strip_html(headers[j])
            words = h_text.split()
            
            # Longest word in header (to prevent splitting)
            max_word_w = 0.0
            for w in words:
                word_w = stringWidth(w, "Times-Bold", 9.0)
                if word_w > max_word_w:
                    max_word_w = word_w
            
            # Total header width on a single line
            total_hdr_w = stringWidth(h_text, "Times-Bold", 9.0)

            min_widths[j] = max_word_w + padding
            max_widths[j] = total_hdr_w + padding

        # 2. Process rows
        for row in rows:
            for j in range(min(num_cols, len(row))):
                val_text = strip_html(row[j])
                words = val_text.split()

                # Longest word in body cell
                max_word_w = 0.0
                for w in words:
                    word_w = stringWidth(w, "Times-Roman", 8.5)
                    if word_w > max_word_w:
                        max_word_w = word_w
                
                # Total body cell width on a single line
                total_body_w = stringWidth(val_text, "Times-Roman", 8.5)

                cell_min = max_word_w + padding
                cell_max = total_body_w + padding

                if cell_min > min_widths[j]:
                    min_widths[j] = cell_min
                if cell_max > max_widths[j]:
                    max_widths[j] = cell_max

        # 3. Distribute available width
        total_min = sum(min_widths)
        total_max = sum(max_widths)

        if total_max <= available_width:
            # Scale up proportionally to fill the page/table width nicely
            scale = available_width / total_max if total_max > 0 else 1.0
            col_widths = [w * scale for w in max_widths]
        else:
            # If total_min exceeds available_width (very rare, but possible),
            # we assign min_widths scaled down.
            if total_min >= available_width:
                scale = available_width / total_min
                col_widths = [w * scale for w in min_widths]
            else:
                # Distribute remaining width proportionally to the difference (max - min)
                col_widths = list(min_widths)
                remaining = available_width - total_min
                deficits = [max_widths[j] - min_widths[j] for j in range(num_cols)]
                total_deficit = sum(deficits)
                if total_deficit > 0:
                    for j in range(num_cols):
                        col_widths[j] += remaining * (deficits[j] / total_deficit)
                else:
                    # If no deficit, split remaining width equally
                    for j in range(num_cols):
                        col_widths[j] += remaining / num_cols

        # Ensure a reasonable minimum column width (e.g. 20pt)
        for j in range(num_cols):
            if col_widths[j] < 20.0:
                col_widths[j] = 20.0

        # 4. Final check and scaling to ensure sum matches available_width exactly
        total_col_width = sum(col_widths)
        if total_col_width != available_width:
            scale = available_width / total_col_width
            col_widths = [w * scale for w in col_widths]

        # Convert to docx Inches if requested
        if is_docx:
            from docx.shared import Inches
            return [Inches(w / 72.0) for w in col_widths]
        
        return col_widths

    def generate_export(
        self,
        export_type: str,
        filters: Dict[str, Any],
        chart_image_base64: Optional[str] = None,
        active_tab: Optional[str] = None,
    ) -> StreamingResponse:
        """
        Generate export (PDF or DOCX) for Consolidated PO Attainment.
        """
        if export_type not in ["pdf", "docx"]:
            raise HTTPException(status_code=400, detail="Invalid export type. Must be 'pdf' or 'docx'.")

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

        base_name = "consolidated_po_attainment_report"
        if active_tab:
            sanitized = "".join([c if c.isalnum() or c == " " else "" for c in active_tab])
            base_name = sanitized.strip().lower().replace(" ", "_")

        try:
            if export_type == "pdf":
                buf = self._generate_pdf(filters, metadata, chart_file_path)
                filename = f"{base_name}.pdf"
                media_type = "application/pdf"
            else:
                buf = self._generate_docx(filters, metadata, chart_file_path)
                filename = f"{base_name}.docx"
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
        
        # 1. Parent Curriculum
        curriculum = db.query(IEMSAcademicBatch).filter(IEMSAcademicBatch.academic_batch_id == filters.get("crclm_id")).first()
        curriculum_name = curriculum.academic_batch_code if curriculum else f"ID: {filters.get('crclm_id')}"
        
        # 2. First Year Curriculum
        fy_name = ""
        fy_id = filters.get("first_year_crclm")
        if fy_id and fy_id > 0:
            fy_cur = db.query(IEMSAcademicBatch).filter(IEMSAcademicBatch.academic_batch_id == fy_id).first()
            if fy_cur:
                fy_name = fy_cur.academic_batch_code

        # 3. Terms
        term_ids = filters.get("term_ids", [])
        terms = db.query(IEMSemester).filter(IEMSemester.semester_id.in_(term_ids)).order_by(IEMSemester.term_name).all()
        term_names = ", ".join([t.term_name for t in terms])
        
        # 4. Org details (logo path, organization name, department name, program title)
        org_name = ""
        dept_name = None
        pgm_title = None
        org_logo_file = None
        
        if curriculum:
            if curriculum.pgm_id:
                pgm_row = db.execute(text("SELECT pgm_title, dept_id FROM iems_program WHERE pgm_id = :pgm_id LIMIT 1"), {"pgm_id": curriculum.pgm_id}).first()
                if pgm_row:
                    pgm_title = pgm_row[0]
                    dept_id = pgm_row[1]
                    if dept_id:
                        dept_row = db.execute(text("SELECT dept_name FROM iems_department WHERE dept_id = :dept_id LIMIT 1"), {"dept_id": dept_id}).first()
                        if dept_row:
                            dept_name = dept_row[0]
                            
            org_row = db.execute(text(
                "SELECT org_name, org_logo, profile_image "
                "FROM iems_organisation "
                "LIMIT 1"
            )).first()
            if org_row:
                org_mapping = org_row._mapping
                org_name = org_mapping.get("org_name") or ""
                org_logo_file = org_mapping.get("profile_image") or org_mapping.get("org_logo")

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
            "first_year_curriculum_name": fy_name,
            "term_names": term_names,
            "org_name": org_name,
            "dept_name": dept_name,
            "pgm_title": pgm_title,
            "logo_path": logo_path,
        }

    def _get_attainment_data(self, filters: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Run the direct PO attainment stored procedure to fetch raw rows."""
        db = self.db
        crclm_id = filters.get("crclm_id")
        first_year_crclm = filters.get("first_year_crclm") or 0
        term_ids = filters.get("term_ids", [])
        core_crs_id = filters.get("core_crs_id") or 0

        # Determine procedure
        count = db.execute(text("SELECT COUNT(*) FROM cudos_tier_ii_po_direct_attainment")).scalar()
        use_tier_ii = count > 0
        procedure_name = "cudos_getTierIIPOAttainmentLevelConsolidated" if use_tier_ii else "cudos_getTier1POAttainmentLevelConsolidated"

        term_ids_str = ",".join(map(str, term_ids))
        core_flag = 1 if core_crs_id == 1 else 0

        sql = f"CALL {procedure_name}(:branch_id, :term_ids, :core_flag, :fy_id)"
        result_set = db.execute(
            text(sql),
            {
                "branch_id": crclm_id,
                "term_ids": term_ids_str,
                "core_flag": core_flag,
                "fy_id": first_year_crclm
            }
        ).fetchall()

        rows = []
        for r in result_set:
            rows.append(dict(r._mapping))
        return rows

    # ============================================================
    # PDF GENERATION (ReportLab)
    # ============================================================
    def _generate_pdf(
        self,
        filters: Dict[str, Any],
        meta: Dict[str, Any],
        chart_file_path: Optional[str],
    ) -> io.BytesIO:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.pdfgen import canvas

        o_name = meta["org_name"]
        d_name = meta["dept_name"]
        p_title = meta["pgm_title"]
        l_path = meta["logo_path"]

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

                    # Draw logo if available
                    if l_path and os.path.exists(l_path):
                        try:
                            self.drawImage(l_path, margin, height - 87, width=40, height=40, mask='auto')
                        except Exception:
                            pass

                    # Draw header separator line (BLACK)
                    self.setStrokeColor(colors.black)
                    self.setLineWidth(1.0)
                    self.line(margin, height - 90, width - margin, height - 90)

                    # 2. Draw bottom border line
                    self.setStrokeColor(colors.HexColor('#999999'))
                    self.setLineWidth(0.5)
                    self.line(margin, 45, width - margin, 45)

                    # Draw page number
                    self.setFont("Times-Roman", 8)
                    self.setFillColor(colors.black)
                    self.drawRightString(width - margin, 30, str(self._pageNumber))
                    
                    # Draw footer center text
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
        is_fy = (filters.get("first_year_crclm") or 0) > 0

        # Title Block
        story.append(Paragraph("Consolidated Program Outcome (PO) Attainment (CCE & SEE)", title_style))
        
        # Metadata Table
        if is_fy:
            meta_table_data = [
                [Paragraph("Curriculum:", meta_label_style), Paragraph(meta["curriculum_name"], meta_val_style),
                 Paragraph("First Year Curriculum:", meta_label_style), Paragraph(meta["first_year_curriculum_name"], meta_val_style)],
                [Paragraph("Term:", meta_label_style), Paragraph(meta["term_names"], meta_val_style),
                 Paragraph("", meta_label_style), Paragraph("", meta_val_style)]
            ]
        else:
            meta_table_data = [
                [Paragraph("Curriculum:", meta_label_style), Paragraph(meta["curriculum_name"], meta_val_style),
                 Paragraph("Term:", meta_label_style), Paragraph(meta["term_names"], meta_val_style)]
            ]

        meta_table = Table(meta_table_data, colWidths=[90, 153, 95, 149])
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

        # Embedded chart image
        if chart_file_path and os.path.exists(chart_file_path):
            img_flowable = Image(chart_file_path, width=487, height=215)
            chart_table = Table([[img_flowable]], colWidths=[487])
            chart_table.setStyle(TableStyle([
                ('ALIGN', (0,0), (-1,-1), 'CENTER'),
                ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ]))
            story.append(Paragraph("Program Outcome (PO) Attainment Chart", section_style))
            story.append(chart_table)
            story.append(Spacer(1, 10))

        # Attainment Table
        story.append(Paragraph("Program Outcomes POs Attainment", section_style))
        raw_rows = self._get_attainment_data(filters)

        if is_fy:
            # First Year consolidated headers
            headers = ["Sl No.", "PO Reference", "Attainment based on Actual Secured Marks %"]
            table_data = [[
                Paragraph("Sl No.", th_header_center),
                Paragraph("PO Reference", th_header_center),
                Paragraph("Attainment based on Actual Secured Marks %", th_header_center)
            ]]
            rows_plain_text = []
            for idx, r in enumerate(raw_rows):
                val = r.get("average_po_direct_attainment")
                val_str = f"{float(val):.2f}%" if val is not None else "0.00%"
                table_data.append([
                    Paragraph(str(idx + 1), tb_cell_center),
                    Paragraph(r.get("po_reference", ""), tb_cell_center),
                    Paragraph(val_str, tb_cell_center)
                ])
                rows_plain_text.append([
                    str(idx + 1),
                    r.get("po_reference", "") or "",
                    val_str
                ])
            col_widths = self.calculate_dynamic_col_widths(headers, rows_plain_text, 487.0)
        else:
            # Standard TIER-II headers (three methods)
            headers = [
                "Sl No.",
                "PO Reference",
                "Attainment based on Threshold method %",
                "Attainment Level",
                "Attainment based on Weighted Average Method %",
                "Attainment Level",
                "Attainment based on Relative Weighted Average Method %",
                "Attainment Level",
            ]
            table_data = [[
                Paragraph("Sl No.", th_header_center),
                Paragraph("PO Reference", th_header_center),
                Paragraph("Attainment based on Threshold method %", th_header_center),
                Paragraph("Attainment Level", th_header_center),
                Paragraph("Attainment based on Weighted Average Method %", th_header_center),
                Paragraph("Attainment Level", th_header_center),
                Paragraph("Attainment based on Relative Weighted Average Method %", th_header_center),
                Paragraph("Attainment Level", th_header_center),
            ]]
            rows_plain_text = []
            for idx, r in enumerate(raw_rows):
                t_pct = r.get("threshold_po_direct_attainment")
                t_lvl = r.get("threshold_po_attainment_level")
                w_pct = r.get("hml_weighted_average_da")
                w_lvl = r.get("hml_wtd_avg_attainment_level")
                r_pct = r.get("hml_weighted_multiply_maplevel_da")
                r_lvl = r.get("hml_wtd_avg_mul_attainment_level")

                t_pct_str = f"{float(t_pct):.2f}%" if t_pct is not None else "0.00%"
                t_lvl_str = f"{float(t_lvl):.2f}" if t_lvl is not None else "0.00"
                w_pct_str = f"{float(w_pct):.2f}%" if w_pct is not None else "0.00%"
                w_lvl_str = f"{float(w_lvl):.2f}" if w_lvl is not None else "0.00"
                r_pct_str = f"{float(r_pct):.2f}%" if r_pct is not None else "0.00%"
                r_lvl_str = f"{float(r_lvl):.2f}" if r_lvl is not None else "0.00"

                table_data.append([
                    Paragraph(str(idx + 1), tb_cell_center),
                    Paragraph(r.get("po_reference", ""), tb_cell_center),
                    Paragraph(t_pct_str, tb_cell_center),
                    Paragraph(t_lvl_str, tb_cell_center),
                    Paragraph(w_pct_str, tb_cell_center),
                    Paragraph(w_lvl_str, tb_cell_center),
                    Paragraph(r_pct_str, tb_cell_center),
                    Paragraph(r_lvl_str, tb_cell_center),
                ])
                rows_plain_text.append([
                    str(idx + 1),
                    r.get("po_reference", "") or "",
                    t_pct_str,
                    t_lvl_str,
                    w_pct_str,
                    w_lvl_str,
                    r_pct_str,
                    r_lvl_str
                ])
            col_widths = self.calculate_dynamic_col_widths(headers, rows_plain_text, 487.0)

        att_table = Table(table_data, colWidths=col_widths, repeatRows=1)
        att_table.setStyle(table_style)
        story.append(att_table)
        story.append(Spacer(1, 10))

        # Note/Formula box Table
        if is_fy:
            note_paras = [
                Paragraph("The above bar graph depicts the overall class performance with respect to the Threshold % for individual Program Outcomes ((POs)). The Attainment % for respective columns is calculated using the below formula.", note_text_style),
                Paragraph("<b>For Attainment based on Actual Secured Marks %</b> = Average of all the Course Outcomes(COs) Attainment % mapped to the respective (PO) (as per the COs to (POs) mapping matrix).", note_text_style)
            ]
        else:
            note_paras = [
                Paragraph("The above bar graph depicts the overall class performance with respect to the Threshold % for individual Program Outcomes (POs). The Attainment % for respective columns is calculated using the below formula.", note_text_style),
                Paragraph("<b>For Attainment based on Threshold method %</b> = Average of all the Course Outcomes (COs) Threshold based Attainment % mapped to the respective PO (as per the COs to POs mapping matrix).", note_text_style),
                Paragraph("<b>For Attainment based on Weighted Average Method %</b> = Average of all the Course Outcomes (COs) Attainment % (Map Level Weighted Attainment %) mapped to the respective PO (as per the COs to POs mapping matrix).", note_text_style),
                Paragraph("<b>For Attainment based on Relative Weighted Average Method %</b> = Sum of all the Course Outcomes (COs) Attainment % (Map Level Weighted * Mapped Value) / Sum of all Mapped Value of the respective PO (as per the COs to POs mapping matrix).", note_text_style)
            ]

        note_table_data = [[Paragraph("<b>Note</b>", th_header_style)]]
        for p in note_paras:
            note_table_data.append([p])

        note_table = Table(note_table_data, colWidths=[487])
        note_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, 0), colors.HexColor('#f3f4f6')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#cccccc')),
            ('LINEBELOW', (0, 0), (0, 0), 0.5, colors.HexColor('#cccccc')),
            ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e5e7eb')),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
            ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ]))
        story.append(note_table)

        # Build Document
        doc.build(
            story,
            canvasmaker=make_numbered_canvas(
                o_name,
                d_name,
                p_title,
                l_path
            )
        )
        return buf

    # ============================================================
    # WORD GENERATION (python-docx)
    # ============================================================
    def _generate_docx(
        self,
        filters: Dict[str, Any],
        meta: Dict[str, Any],
        chart_file_path: Optional[str],
    ) -> io.BytesIO:
        from docx import Document
        from docx.shared import Inches, Pt, RGBColor
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        from docx.enum.table import WD_TABLE_ALIGNMENT
        from docx.oxml import OxmlElement
        from docx.oxml.ns import qn

        def add_docx_heading(doc_ref, text, level=2):
            p = doc_ref.add_heading(level=level)
            p.text = ""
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
                    set_cell_borders(
                        cell, 
                        top={'val': 'single', 'sz': 4, 'color': 'DDDDDD'},
                        bottom={'val': 'single', 'sz': 4, 'color': 'DDDDDD'},
                        left={'val': 'single', 'sz': 4, 'color': 'DDDDDD'},
                        right={'val': 'single', 'sz': 4, 'color': 'DDDDDD'}
                    )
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
        is_fy = (filters.get("first_year_crclm") or 0) > 0
        
        for s in doc.sections:
            s.top_margin = Inches(0.75)
            s.bottom_margin = Inches(0.75)
            s.left_margin = Inches(0.75)
            s.right_margin = Inches(0.75)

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
                h_font.color.rgb = RGBColor(31, 78, 91)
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
        
        header_tbl = header.add_table(rows=1, cols=2, width=Inches(7.0))
        header_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        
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
        
        h_run = txt_para.add_run(meta["org_name"] or "Institution")
        h_run.bold = True
        h_run.font.name = 'Times New Roman'
        h_run.font.size = Pt(11)
        
        if meta["dept_name"]:
            txt_para.add_run("\n")
            dept_run = txt_para.add_run(meta["dept_name"].upper())
            dept_run.font.name = 'Times New Roman'
            dept_run.font.size = Pt(9.5)
            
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
        
        set_cell_borders(f_cell_left, top={'val': 'single', 'sz': 4, 'color': '999999'})
        set_cell_borders(f_cell_center, top={'val': 'single', 'sz': 4, 'color': '999999'})
        set_cell_borders(f_cell_right, top={'val': 'single', 'sz': 4, 'color': '999999'})
        
        f_p_center = f_cell_center.paragraphs[0]
        f_p_center.alignment = WD_ALIGN_PARAGRAPH.CENTER
        f_p_center.paragraph_format.space_before = Pt(4)
        fl_run = f_p_center.add_run("Powered by www.ioncudos.com")
        fl_run.font.name = 'Times New Roman'
        fl_run.font.size = Pt(8.5)
        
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
        title_text = "Consolidated Program Outcome (PO) Attainment (CCE & SEE)"
        r_title = p_title.add_run(title_text)
        r_title.bold = True
        r_title.font.name = 'Times New Roman'
        r_title.font.size = Pt(13)
        r_title.font.color.rgb = RGBColor(194, 39, 45)
        p_title.alignment = WD_ALIGN_PARAGRAPH.LEFT

        # Metadata Table
        meta_rows = 2 if is_fy else 1
        meta_tbl = doc.add_table(rows=meta_rows, cols=2)
        meta_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        for r_idx in range(meta_rows):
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
            shading = OxmlElement('w:shd')
            shading.set(qn('w:val'), 'clear')
            shading.set(qn('w:color'), 'auto')
            shading.set(qn('w:fill'), 'F9FAFB')
            cell._tc.get_or_add_tcPr().append(shading)

        if is_fy:
            fill_meta_cell(meta_tbl.cell(0, 0), "Curriculum:", meta["curriculum_name"])
            fill_meta_cell(meta_tbl.cell(0, 1), "First Year Curriculum:", meta["first_year_curriculum_name"])
            fill_meta_cell(meta_tbl.cell(1, 0), "Term:", meta["term_names"])
            fill_meta_cell(meta_tbl.cell(1, 1), "", "")
        else:
            fill_meta_cell(meta_tbl.cell(0, 0), "Curriculum:", meta["curriculum_name"])
            fill_meta_cell(meta_tbl.cell(0, 1), "Term:", meta["term_names"])

        # Insert Graph Image
        if chart_file_path and os.path.exists(chart_file_path):
            add_docx_heading(doc, "Program Outcome (PO) Attainment Chart", level=2)
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.space_before = Pt(8)
            p_img.paragraph_format.space_after = Pt(12)
            p_img.add_run().add_picture(chart_file_path, width=Inches(6.7))

        add_docx_heading(doc, "Program Outcomes POs Attainment", level=2)
        raw_rows = self._get_attainment_data(filters)

        if is_fy:
            headers = ["Sl No.", "PO Reference", "Attainment based on Actual Secured Marks %"]
            att_table = doc.add_table(rows=1, cols=3)
            hdr_cells = att_table.rows[0].cells
            hdr_cells[0].text = "Sl No."
            hdr_cells[1].text = "PO Reference"
            hdr_cells[2].text = "Attainment based on Actual Secured Marks %"

            rows_plain_text = []
            for idx, r in enumerate(raw_rows):
                val = r.get("average_po_direct_attainment")
                val_str = f"{float(val):.2f}%" if val is not None else "0.00%"
                row_cells = att_table.add_row().cells
                row_cells[0].text = str(idx + 1)
                row_cells[1].text = r.get("po_reference", "")
                row_cells[2].text = val_str
                rows_plain_text.append([
                    str(idx + 1),
                    r.get("po_reference", "") or "",
                    val_str
                ])
            col_widths = self.calculate_dynamic_col_widths(headers, rows_plain_text, 504.0, is_docx=True)
            style_docx_table(att_table, col_widths)
        else:
            headers = [
                "Sl No.",
                "PO Reference",
                "Attainment based on Threshold method %",
                "Attainment Level",
                "Attainment based on Weighted Average Method %",
                "Attainment Level",
                "Attainment based on Relative Weighted Average Method %",
                "Attainment Level",
            ]
            att_table = doc.add_table(rows=1, cols=8)
            hdr_cells = att_table.rows[0].cells
            hdr_cells[0].text = "Sl No."
            hdr_cells[1].text = "PO Reference"
            hdr_cells[2].text = "Attainment based on Threshold method %"
            hdr_cells[3].text = "Attainment Level"
            hdr_cells[4].text = "Attainment based on Weighted Average Method %"
            hdr_cells[5].text = "Attainment Level"
            hdr_cells[6].text = "Attainment based on Relative Weighted Average Method %"
            hdr_cells[7].text = "Attainment Level"

            rows_plain_text = []
            for idx, r in enumerate(raw_rows):
                t_pct = r.get("threshold_po_direct_attainment")
                t_lvl = r.get("threshold_po_attainment_level")
                w_pct = r.get("hml_weighted_average_da")
                w_lvl = r.get("hml_wtd_avg_attainment_level")
                r_pct = r.get("hml_weighted_multiply_maplevel_da")
                r_lvl = r.get("hml_wtd_avg_mul_attainment_level")

                t_pct_str = f"{float(t_pct):.2f}%" if t_pct is not None else "0.00%"
                t_lvl_str = f"{float(t_lvl):.2f}" if t_lvl is not None else "0.00"
                w_pct_str = f"{float(w_pct):.2f}%" if w_pct is not None else "0.00%"
                w_lvl_str = f"{float(w_lvl):.2f}" if w_lvl is not None else "0.00"
                r_pct_str = f"{float(r_pct):.2f}%" if r_pct is not None else "0.00%"
                r_lvl_str = f"{float(r_lvl):.2f}" if r_lvl is not None else "0.00"

                row_cells = att_table.add_row().cells
                row_cells[0].text = str(idx + 1)
                row_cells[1].text = r.get("po_reference", "")
                row_cells[2].text = t_pct_str
                row_cells[3].text = t_lvl_str
                row_cells[4].text = w_pct_str
                row_cells[5].text = w_lvl_str
                row_cells[6].text = r_pct_str
                row_cells[7].text = r_lvl_str

                rows_plain_text.append([
                    str(idx + 1),
                    r.get("po_reference", "") or "",
                    t_pct_str,
                    t_lvl_str,
                    w_pct_str,
                    w_lvl_str,
                    r_pct_str,
                    r_lvl_str
                ])
            col_widths = self.calculate_dynamic_col_widths(headers, rows_plain_text, 504.0, is_docx=True)
            style_docx_table(att_table, col_widths)

        # Note Box Table
        doc.add_paragraph().paragraph_format.space_before = Pt(8) # spacing
        note_tbl = doc.add_table(rows=2, cols=1)
        note_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        note_tbl.rows[0].cells[0].width = Inches(7.0)
        note_tbl.rows[1].cells[0].width = Inches(7.0)

        cell_hdr = note_tbl.cell(0, 0)
        p_hdr = cell_hdr.paragraphs[0]
        p_hdr.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p_hdr.paragraph_format.space_before = Pt(4)
        p_hdr.paragraph_format.space_after = Pt(4)
        p_hdr.paragraph_format.left_indent = Pt(6)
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

        if is_fy:
            p_cnt.add_run(
                "The above bar graph depicts the overall class performance with respect to the "
                "Threshold % for individual Program Outcomes ((POs)). The Attainment % for respective "
                "columns is calculated using the below formula.\n\n"
            )
            r_f = p_cnt.add_run("For Attainment based on Actual Secured Marks % = Average of all the Course Outcomes(COs) Attainment % mapped to the respective (PO) (as per the COs to (POs) mapping matrix).")
            r_f.bold = True
        else:
            p_cnt.add_run(
                "The above bar graph depicts the overall class performance with respect to the Threshold % for individual Program Outcomes (POs). The Attainment % for respective columns is calculated using the below formula.\n\n"
            )
            r_f1 = p_cnt.add_run("For Attainment based on Threshold method % = Average of all the Course Outcomes (COs) Threshold based Attainment % mapped to the respective PO (as per the COs to POs mapping matrix).\n\n")
            r_f1.bold = True
            r_f2 = p_cnt.add_run("For Attainment based on Weighted Average Method % = Average of all the Course Outcomes (COs) Attainment % (Map Level Weighted Attainment %) mapped to the respective PO (as per the COs to POs mapping matrix).\n\n")
            r_f2.bold = True
            r_f3 = p_cnt.add_run("For Attainment based on Relative Weighted Average Method % = Sum of all the Course Outcomes (COs) Attainment % (Map Level Weighted * Mapped Value) / Sum of all Mapped Value of the respective PO (as per the COs to POs mapping matrix).")
            r_f3.bold = True

        for p_inner in cell_cnt.paragraphs:
            for run in p_inner.runs:
                run.font.name = 'Times New Roman'
                run.font.size = Pt(9)

        set_cell_borders(cell_hdr, top={'val':'single', 'sz':4, 'color':'CCCCCC'}, bottom={'val':'single', 'sz':4, 'color':'CCCCCC'}, left={'val':'single', 'sz':4, 'color':'CCCCCC'}, right={'val':'single', 'sz':4, 'color':'CCCCCC'})
        set_cell_borders(cell_cnt, top={'val':'single', 'sz':4, 'color':'CCCCCC'}, bottom={'val':'single', 'sz':4, 'color':'CCCCCC'}, left={'val':'single', 'sz':4, 'color':'CCCCCC'}, right={'val':'single', 'sz':4, 'color':'CCCCCC'})

        # Save to buffer
        buf = io.BytesIO()
        doc.save(buf)
        return buf
