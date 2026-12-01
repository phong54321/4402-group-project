# Handles Doctors & Departments & Rooms
class Doctor:
    doctor_id: int
    doctor_name: str
    doctor_email: str
    doctor_dob: str
    doctor_is_male: bool
    doctor_salary: int
    doctor_dept: str
    def print(self):
        print(f"Patient id: {self.doctor_id} Name: {self.doctor_name} Email: {self.doctor_email} Date of birth: {self.doctor_dob} Is Male: {self.doctor_is_male} Salary: {self.doctor_salary} Department: {self.doctor_dept}")

class Dept:
    dept_name: str
    dept_building_wing: str
    dept_budget: int
    def print(self):
        print(f"Department name: {self.dept_name} Building Wing: {self.dept_building_wing} Budget: {self.dept_budget}")