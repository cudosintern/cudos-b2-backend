from typing import List, Dict, Any

class MTECalculator:

    @staticmethod
    def calculate_raw_attainment(
        raw_marks: List[Any],
        attainment_levels: List[Any],
        mte_weightage: float,
        clos: List[Any]
    ) -> Dict[str, Any]:
        """
        Calculates CO attainment directly from raw student marks (CO_CALCULATION_TYPE = 3).
        Follows formulas in PDF Section 7.1 to 7.6.
        """
        # Step 1: Group raw marks by (student_usn, clo_id)
        # Each entry in raw_marks has: student_usn, student_name, clo_id, secured_marks, mapped_marks, mapped_percentage
        student_co_scores = {}
        student_names = {}  # usn -> name
        
        for mark in raw_marks:
            usn = mark.student_usn
            name = mark.student_name
            clo_id = mark.clo_id
            
            student_names[usn] = name
            key = (usn, clo_id)
            if key not in student_co_scores:
                student_co_scores[key] = {
                    "secured_sum": 0.0,
                    "max_sum": 0.0
                }
            
            # secured_marks_mapped = secured_marks * mapped_percentage / 100
            secured_mapped = float(mark.secured_marks or 0.0) * float(mark.mapped_percentage or 100.0) / 100.0
            student_co_scores[key]["secured_sum"] += secured_mapped
            student_co_scores[key]["max_sum"] += float(mark.mapped_marks or 0.0) * float(mark.mapped_percentage or 100.0) / 100.0

        # Step 2: Compute student_co_percentage for each student and CO
        # Grouped by clo_id: List of student percentages
        co_student_pcts = {}
        for (usn, clo_id), score in student_co_scores.items():
            max_sum = score["max_sum"]
            pct = (score["secured_sum"] * 100.0 / max_sum) if max_sum > 0 else 0.0
            if clo_id not in co_student_pcts:
                co_student_pcts[clo_id] = []
            co_student_pcts[clo_id].append({
                "usn": usn,
                "name": student_names.get(usn, ""),
                "pct": pct
            })

        # Step 3: Compute attainment levels and thresholds for each CO
        co_rows = []
        for clo in clos:
            clo_id = clo.clo_id
            clo_code = clo.clo_code or f"CO{clo_id}"
            clo_statement = clo.clo_statement or ""
            
            pct_list = co_student_pcts.get(clo_id, [])
            total_students = len(pct_list)
            
            if total_students == 0:
                # No student data for this CO
                co_rows.append({
                    "clo_id": clo_id,
                    "clo_code": clo_code,
                    "clo_statement": clo_statement,
                    "threshold_direct_attainment": 0.0,
                    "threshold_direct_attainment_display": "0.00%",
                    "average_direct_attainment": 0.0,
                    "average_direct_attainment_display": "0.00%",
                    "attainment_level": 0.0,
                    "weighted_threshold_attainment": 0.0
                })
                continue
                
            # Compute average direct attainment for the CO
            avg_direct = sum(item["pct"] for item in pct_list) / total_students
            
            # Now we find the highest matching attainment level
            # We evaluate each level rule in attainment_levels
            # levels must be sorted ascending by value. We search descending to find the highest matching level
            best_level_value = 0.0
            matching_threshold_attainment = 0.0
            
            # We'll calculate the threshold attainment using the rule of the highest matched level.
            # If no level matches, we use the lowest level rule (or default rule) to display the threshold attainment.
            # Let's find the match starting from the highest level down to 1
            sorted_levels = sorted(attainment_levels, key=lambda l: l.attainment_level_value, reverse=True)
            
            matched = False
            for rule in sorted_levels:
                target_marks_pct = float(rule.mte_target_percentage or 0.0)
                direct_stud_pct = float(rule.mte_direct_percentage or 0.0)
                operator = rule.conditional_opr or ">="
                if operator not in [">=", ">", "<=", "<", "="]:
                    operator = ">="
                
                # Count students meeting the target marks threshold
                count_above = 0
                for item in pct_list:
                    val = item["pct"]
                    if operator == ">=" and val >= target_marks_pct:
                        count_above += 1
                    elif operator == ">" and val > target_marks_pct:
                        count_above += 1
                    elif operator == "<=" and val <= target_marks_pct:
                        count_above += 1
                    elif operator == "<" and val < target_marks_pct:
                        count_above += 1
                    elif operator == "=" and val == target_marks_pct:
                        count_above += 1
                
                # Calculate percentage of students meeting this rule
                thresh_pct = (count_above * 100.0 / total_students)
                
                if thresh_pct >= direct_stud_pct and not matched:
                    best_level_value = float(rule.attainment_level_value)
                    matching_threshold_attainment = thresh_pct
                    matched = True
                elif not matched:
                    # If this is the lowest level or we haven't found any match, we keep the last evaluated threshold
                    # as the display value
                    matching_threshold_attainment = thresh_pct

            # If no levels are matched, the level is 0
            if not matched:
                best_level_value = 0.0

            weighted_val = (matching_threshold_attainment * mte_weightage / 100.0)

            co_rows.append({
                "clo_id": clo_id,
                "clo_code": clo_code,
                "clo_statement": clo_statement,
                "threshold_direct_attainment": round(matching_threshold_attainment, 2),
                "threshold_direct_attainment_display": f"{matching_threshold_attainment:.2f}%",
                "average_direct_attainment": round(avg_direct, 2),
                "average_direct_attainment_display": f"{avg_direct:.2f}%",
                "attainment_level": round(best_level_value, 2),
                "weighted_threshold_attainment": round(weighted_val, 2)
            })
            
        return co_rows

    @staticmethod
    def calculate_precomputed_attainment(
        precomputed_rows: List[Any],
        mte_weightage: float,
        clos: List[Any]
    ) -> List[Dict[str, Any]]:
        """
        Calculates CO attainment by averaging precomputed rows (CO_CALCULATION_TYPE != 3).
        Follows formulas in PDF Section 7.7.
        """
        grouped_rows = {}
        for row in precomputed_rows:
            clo_id = row.clo_id
            if clo_id not in grouped_rows:
                grouped_rows[clo_id] = []
            grouped_rows[clo_id].append(row)
            
        co_rows = []
        for clo in clos:
            clo_id = clo.clo_id
            clo_code = clo.clo_code or f"CO{clo_id}"
            clo_statement = clo.clo_statement or ""
            
            rows = grouped_rows.get(clo_id, [])
            total_occasions = len(rows)
            
            if total_occasions == 0:
                co_rows.append({
                    "clo_id": clo_id,
                    "clo_code": clo_code,
                    "clo_statement": clo_statement,
                    "threshold_direct_attainment": 0.0,
                    "threshold_direct_attainment_display": "0.00%",
                    "average_direct_attainment": 0.0,
                    "average_direct_attainment_display": "0.00%",
                    "attainment_level": 0.0,
                    "weighted_threshold_attainment": 0.0
                })
                continue
                
            avg_threshold = sum(float(r.threshold_direct_attainment or 0.0) for r in rows) / total_occasions
            avg_average = sum(float(r.average_direct_attainment or 0.0) for r in rows) / total_occasions
            avg_level = sum(float(r.attainment_level or 0.0) for r in rows) / total_occasions
            
            weighted_val = (avg_threshold * mte_weightage / 100.0)
            
            co_rows.append({
                "clo_id": clo_id,
                "clo_code": clo_code,
                "clo_statement": clo_statement,
                "threshold_direct_attainment": round(avg_threshold, 2),
                "threshold_direct_attainment_display": f"{avg_threshold:.2f}%",
                "average_direct_attainment": round(avg_average, 2),
                "average_direct_attainment_display": f"{avg_average:.2f}%",
                "attainment_level": round(avg_level, 2),
                "weighted_threshold_attainment": round(weighted_val, 2)
            })
            
        return co_rows

    @staticmethod
    def calculate_student_overall_attainment(
        raw_marks: List[Any],
        attainment_levels: List[Any],
        mte_weightage: float
    ) -> List[Dict[str, Any]]:
        student_co_scores = {}
        student_names = {}
        
        for mark in raw_marks:
            usn = mark.student_usn
            name = mark.student_name
            clo_id = mark.clo_id
            
            student_names[usn] = name
            key = (usn, clo_id)
            if key not in student_co_scores:
                student_co_scores[key] = {
                    "secured_sum": 0.0,
                    "max_sum": 0.0
                }
            
            secured_mapped = float(mark.secured_marks or 0.0) * float(mark.mapped_percentage or 100.0) / 100.0
            student_co_scores[key]["secured_sum"] += secured_mapped
            student_co_scores[key]["max_sum"] += float(mark.mapped_marks or 0.0) * float(mark.mapped_percentage or 100.0) / 100.0

        student_rows = []
        for (usn, clo_id), score in student_co_scores.items():
            max_sum = score["max_sum"]
            student_co_pct = (score["secured_sum"] * 100.0 / max_sum) if max_sum > 0 else 0.0
            
            best_level = 0.0
            sorted_levels = sorted(attainment_levels, key=lambda l: l.attainment_level_value, reverse=True)
            matched = False
            for rule in sorted_levels:
                target_marks_pct = float(rule.mte_target_percentage or 0.0)
                operator = rule.conditional_opr or ">="
                if operator not in [">=", ">", "<=", "<", "="]:
                    operator = ">="
                
                is_above = False
                if operator == ">=" and student_co_pct >= target_marks_pct:
                    is_above = True
                elif operator == ">" and student_co_pct > target_marks_pct:
                    is_above = True
                elif operator == "<=" and student_co_pct <= target_marks_pct:
                    is_above = True
                elif operator == "<" and student_co_pct < target_marks_pct:
                    is_above = True
                elif operator == "=" and student_co_pct == target_marks_pct:
                    is_above = True
                    
                if is_above and not matched:
                    best_level = float(rule.attainment_level_value)
                    matched = True
                    
            student_rows.append({
                "student_usn": usn,
                "student_name": student_names.get(usn, ""),
                "clo_id": clo_id,
                "average_clo_da_attainment": round(student_co_pct, 2),
                "threshold_clo_da_attainment": 1.0 if matched else 0.0,
                "individual_weightage": mte_weightage,
                "individual_da_percentage": round(student_co_pct * mte_weightage / 100.0, 2),
                "attainment_level": round(best_level, 2)
            })
            
        return student_rows

    @staticmethod
    def calculate_student_overall_precomputed(
        student_ao_rows: List[Any],
        mte_weightage: float
    ) -> List[Dict[str, Any]]:
        grouped = {}
        student_names = {}
        for row in student_ao_rows:
            key = (row.student_usn, row.clo_id)
            student_names[row.student_usn] = row.student_name
            if key not in grouped:
                grouped[key] = []
            grouped[key].append(row)
            
        student_rows = []
        for (usn, clo_id), rows in grouped.items():
            total = len(rows)
            avg_attain = sum(float(r.average_direct_attainment or 0.0) for r in rows) / total
            avg_thresh = sum(float(r.threshold_direct_attainment or 0.0) for r in rows) / total
            avg_level = sum(float(r.attainment_level or 0.0) for r in rows) / total
            
            student_rows.append({
                "student_usn": usn,
                "student_name": student_names.get(usn, ""),
                "clo_id": clo_id,
                "average_clo_da_attainment": round(avg_attain, 2),
                "threshold_clo_da_attainment": round(avg_thresh, 2),
                "individual_weightage": mte_weightage,
                "individual_da_percentage": round(avg_attain * mte_weightage / 100.0, 2),
                "attainment_level": round(avg_level, 2)
            })
        return student_rows
