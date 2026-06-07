from pydantic import BaseModel
from typing import Optional

class FacultyProfileSave(BaseModel):
    id: int

    title: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    mobile: Optional[str] = None
    aadhar_number: Optional[str] = None
    DOB: Optional[str] = None

    university: Optional[str] = None
    user_qualification: Optional[int] = None
    phd_status_data: Optional[int] = None

    base_dept_id: Optional[int] = None
    user_dept_id: Optional[int] = None

    present_address: Optional[str] = None
    permanent_address: Optional[str] = None
    user_website: Optional[str] = None
    blood_group: Optional[str] = None

    emp_no: Optional[str] = None
    faculty_type: Optional[int] = None
    year_of_joining: Optional[str] = None
    resign_date: Optional[str] = None

    teach_experiance: Optional[int] = None
    indurtrial_experiance: Optional[int] = None
    user_experience: Optional[float] = None

    faculty_serving: Optional[int] = None
    designation: Optional[int] = None

    salary_pay: Optional[float] = None
    last_promotion: Optional[str] = None
    retirement_date: Optional[str] = None

    remarks: Optional[str] = None
    responsibilities: Optional[str] = None

    heighest_qualification: Optional[int] = None
    research_interrest: Optional[str] = None
    user_specialization: Optional[str] = None
    skills: Optional[str] = None

    phd_from: Optional[str] = None
    superviser: Optional[str] = None
    phd_topic: Optional[str] = None
    phd_url: Optional[str] = None
    phd_status: Optional[int] = None

    registration_year: Optional[int] = None
    phd_assessment_year: Optional[int] = None

    guidance_within_org: Optional[int] = None
    guidance_outside_org: Optional[int] = None

    faculty_mode: Optional[int] = None