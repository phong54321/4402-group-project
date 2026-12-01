import sqlite3
from datetime import date

DEBUG = False
databaseInitialized = False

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

def connect():
    conn = sqlite3.connect('database.db')
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def runSql(path, display=False):
    conn = connect()

    with open(path) as file:
        text = file.read()

        if display:
            cursor = conn.execute(text)
            print(text)

            for row in cursor.fetchall():
                print(row)
        else:
            conn.executescript(text)

    conn.close()

def initDB() :
    print('Initializing database...')
    runSql("sql/schema.sql")
    global databaseInitialized
    databaseInitialized = True


def destroyDB() :
    runSql("sql/clear.sql")
    global databaseInitialized
    databaseInitialized = False



def insertDoctor(doctor : Doctor):

    if doctor.doctor_dept is None:
        raise ValueError("Tried to insert doctor with no department field.")
    if not departmentExists(doctor.doctor_dept):
        print("Tried to insert doctor with invalid department field.")
        raise sqlite3.IntegrityError("Tried to insert doctor with invalid department field.")

    conn = connect()
    try:
        cursor = conn.execute(
            """
            INSERT INTO doctors (doctor_name, doctor_email, doctor_dob, doctor_is_male, doctor_salary)
            VALUES(?, ?, ?, ?, ?)
            """,
            (doctor.doctor_name, doctor.doctor_email, doctor.doctor_dob, doctor.doctor_is_male, doctor.doctor_salary),
        )

        newDoctorID = cursor.lastrowid
        doctor.doctor_id = newDoctorID

        cursor = conn.execute(
            "SELECT 1 FROM depts WHERE dept_name = ? LIMIT 1", (doctor.doctor_dept,)
        )

        exists = (cursor.fetchone() is not None)

        if not exists:
            raise sqlite3.IntegrityError(f"Tried to add doctor to department {doctor.doctor_dept} that does not exist.")
        else:
            cursor = conn.execute(
                """
                INSERT INTO in_dept(doctor_id, dept_name) 
                VALUES(?, ?)
                """,
                (doctor.doctor_id, doctor.doctor_dept,),
            )

        conn.commit()

        if DEBUG:
            print("new doctor id: ", doctor.doctor_id)
        
        return doctor
    except sqlite3.Error as e:
        print(f"SQLite error: {e}")
        raise e
    finally:
        conn.close()

def updateDoctor(doctor: Doctor):
    if doctor.doctor_id is None:
        raise ValueError("doctor_id is None")
    conn = connect()
    try:
        if doctor.doctor_name is not None:
            cursor = conn.execute(
                """
                UPDATE doctors SET doctor_name = ? WHERE doctor_id = ?
                """,
                (doctor.doctor_name, doctor.doctor_id),
            )
        if doctor.doctor_email is not None:
            cursor = conn.execute(
                """
                UPDATE doctors SET doctor_email = ? WHERE doctor_id = ?
                """,
                (doctor.doctor_email, doctor.doctor_id),
            )
        if doctor.doctor_dob is not None:
            cursor = conn.execute(
                """
                UPDATE doctors SET doctor_dob = ? WHERE doctor_id = ?
                """,
                (doctor.doctor_dob, doctor.doctor_id),
            )
        if doctor.doctor_is_male is not None:
            cursor = conn.execute(
                """
                UPDATE doctors SET doctor_is_male = ? WHERE doctor_id = ?
                """,
                (doctor.doctor_is_male, doctor.doctor_id),
            )
        if doctor.doctor_salary is not None:
            cursor = conn.execute(
                """
                UPDATE doctors SET doctor_salary = ? WHERE doctor_id = ?
                """,
                (doctor.doctor_salary, doctor.doctor_id),
            )
        if doctor.doctor_dept is not None:
            if not departmentExists(doctor.doctor_dept):
                raise sqlite3.IntegrityError("Tried to update a doctor's department to one that does not exist in the database.")
            cursor = conn.execute(
                """
                INSERT OR REPLACE INTO in_dept (doctor_id, dept_name) VALUES (?, ?)
                """,
                (doctor.doctor_id, doctor.doctor_dept),
            )
        conn.commit()
    except sqlite3.Error as e:
        print(f"SQLite error: {e}")
        raise e
    finally:
        conn.close()

def deletePatient(patientID : int) :

    conn = connect()
    try:
        cursor = conn.execute(
            """
            DELETE FROM patients WHERE patient_id = ?
            """,
            (patientID,),
        )
        conn.commit()
    except sqlite3.Error as e:
        print(f"SQLite error: {e}")
    finally:
        conn.close()

def deleteDoctor(doctorID : int) :
    conn = connect()
    try:
        cursor = conn.execute(
            """
            DELETE FROM doctors WHERE doctor_id = ?
            """,
            (doctorID,),
        )
        conn.commit()
    except sqlite3.Error as e:
        print(f"SQLite error: {e}")
        raise e
    finally:
        conn.close()



def grabDoctor(doctorID : int) -> Doctor:

    conn = connect()
    try:
        cursor = conn.execute(
            """
            SELECT doctor_name, doctor_email, doctor_dob, doctor_is_male, doctor_salary FROM doctors WHERE doctor_id = ?
            """,
            (doctorID,),
        )
        row = cursor.fetchone()
        if row is None:
            raise sqlite3.IntegrityError("This doctor ID is not valid.")
        else:
            doctor = Doctor()
            doctor.doctor_id = doctorID
            doctor.doctor_name = row[0]
            doctor.doctor_email = row[1]
            doctor.doctor_dob = row[2]
            doctor.doctor_is_male = row[3]
            doctor.doctor_salary = row[4]

        if DEBUG:
            print("getting doctor dept..")

        cursor = conn.execute(
            """
            SELECT dept_name FROM in_dept WHERE doctor_id = ?
            """,
            (doctorID,),
        )
        row = cursor.fetchone()
        if row is None:
            raise sqlite3.IntegrityError("The doctor ID you attempted to query is not valid.")
        else:
            doctor.doctor_dept = row[0]

        return doctor

    except sqlite3.Error as e:
        print(f"SQLite error: {e}")
        raise e
    finally:
        conn.close()

def doctorExists(doctorID : int) -> bool:
    conn = connect()
    try:
        cursor = conn.execute(
            """SELECT 1 FROM doctors WHERE doctor_id = ? LIMIT 1""", (doctorID,),
        )
        return (cursor.fetchone() is not None)
    except sqlite3.Error as e:
        print(f"SQLite error: {e}")
        raise e
    finally:
        conn.close()

def insertDept(dept : Dept) -> Dept:

    conn = connect()
    try:
        cursor = conn.execute(
            """
            INSERT INTO depts(dept_name, dept_building_wing, dept_budget)
            VALUES(?, ?, ?)
            """,
            (dept.dept_name, dept.dept_building_wing, dept.dept_budget),
        )

        conn.commit()

        if DEBUG:
            print("new dept name: ", dept.dept_name)
        
        return dept

    except sqlite3.Error as e:
        print(f"SQLite error: {e}")
        raise e
    finally:
        conn.close()

def updateDept(dept : Dept) -> Dept:

    if not departmentExists(dept.dept_name):
        print(f"tried to update a department \"{dept.dept_name}\" that does not exist")
        return Dept()

    conn = connect()
    try:

        if dept.dept_building_wing is not None:
            cursor = conn.execute(
                """
                UPDATE depts SET dept_building_wing = ? WHERE dept_name = ?
                """,
                (dept.dept_building_wing, dept.dept_name,),
            )

        if dept.dept_budget is not None:
            cursor = conn.execute(
                """
                UPDATE depts SET dept_budget = ? WHERE dept_name = ?
                """,
                (dept.dept_budget, dept.dept_name,),
            )

        conn.commit()

        return dept

    except sqlite3.Error as e:
        print(f"SQLite error: {e}")
        raise e
    finally:
        conn.close()

def getDepartment(deptName : str) -> Dept:

    if not departmentExists(deptName):
        return Dept()

    conn = connect()
    try:
        cursor = conn.execute(
            """
            SELECT dept_building_wing, dept_budget FROM depts WHERE dept_name = ?
            """,
            (deptName,),
        )
        row = cursor.fetchone()
        if row is None:
            raise sqlite3.IntegrityError(f"The dept name {deptName} does not exist in the database.")
        dept = Dept()
        dept.dept_name = deptName
        dept.dept_building_wing = row[0]
        dept.dept_budget = row[1]
        return dept
    except sqlite3.Error as e:
        print(f"SQLite error: {e}")
        raise e
    finally:
        conn.close()

def deleteDepartment(deptName : str) :

    if not departmentExists(deptName):
        return

    conn = connect()
    try:
        cursor = conn.execute(
            """
            DELETE FROM depts WHERE dept_name = ?
            """,
            (deptName,),
        )
        conn.commit()
    except sqlite3.Error as e:
        print(f"SQLite error: {e}")
        raise e
    finally:
        conn.close()

def departmentExists(deptName : str) -> bool :
    conn = connect()
    try:
        cursor = conn.execute(
            """SELECT 1 FROM depts WHERE dept_name = ? LIMIT 1""", (deptName,),
        )
        return (cursor.fetchone() is not None)
    except sqlite3.Error as e:
        return False
    finally:
        conn.close()

def doctorTreatsPatient(patientID: int, doctorID: int) -> bool :
    if not patientExists(patientID):
        return False
    if not doctorExists(doctorID):
        return False
    conn = connect()
    try:
        cursor = conn.execute(
            """
            SELECT 1 FROM treats WHERE doctor_id = ? AND patient_id = ? LIMIT 1
            """,
            (doctorID, patientID),
        )
        return (cursor.fetchone() is not None)
    except sqlite3.Error as e:
        return False
    finally:
        conn.close()

def doctorNowTreatsPatient(patientID : int, doctorID : int):

    if not doctorExists(doctorID):
        print("doctor does not exist at id: ", doctorID)
        return

    if not patientExists(patientID):
        print("patient does not exist at id: ", patientID)
        return

    if doctorTreatsPatient(patientID, doctorID):
        print("doctor already treats this patient.")
        return

    conn = connect()
    try:
        cursor = conn.execute(
            """
            INSERT INTO treats(patient_id, doctor_id)
            VALUES (?, ?)
            """,
            (patientID, doctorID),
        )
        conn.commit()
    except sqlite3.Error as e:
        print(f"SQLite error: {e}")
        raise e
    finally:
        conn.close()

def doctorNoLongerTreatsPatient(patientID : int, doctorID : int):

    if not doctorTreatsPatient(patientID, doctorID):
        return

    conn = connect()
    try:
        cursor = conn.execute(
            """
            DELETE FROM treats WHERE patient_id = ? AND doctor_id = ?
            """,
            (patientID, doctorID),
        )
        conn.commit()
    except sqlite3.Error as e:
        print(f"SQLite error: {e}")
        raise e
    finally:
        conn.close()

def getPatientsTreatedByDoctor(doctorID : int) -> list[Patient]:
    if not doctorExists(doctorID):
        return []
    conn = connect()
    try:
        cursor = conn.execute(
            """
            SELECT patient_id, patient_name, patient_email, patient_dob, patient_is_male
            FROM patients
            WHERE patient_id in (SELECT patient_id FROM treats WHERE doctor_id = ?)
            ORDER BY patient_name
            """,
            (doctorID,),
        )
        rows = cursor.fetchall()
        patients = []
        for row in rows:
            patient = Patient()
            patient.patient_id = row[0]
            patient.patient_name = row[1]
            patient.patient_email = row[2]
            patient.patient_dob = row[3]
            patient.patient_is_male = row[4]
            patients.append(patient)

        if DEBUG:
            print("getting patients treats by doctor. size: ", len(patients))
        
        return patients

    except sqlite3.Error as e:
        print(f"SQLite error: {e}")
        raise e
    finally:
        conn.close()

def listofDepartments() -> list[Dept]:
    conn = connect()
    try:
        cursor = conn.execute(
            """
            SELECT dept_name, dept_building_wing, dept_budget FROM depts
            """
        )
        rows = cursor.fetchall()
        departments = []
        for row in rows:
            dept = Dept()
            dept.dept_name = row[0]
            dept.dept_building_wing = row[1]
            dept.dept_budget = row[2]
            departments.append(dept)
        return departments
    except sqlite3.Error as e:
        print(f"SQLite error: {e}")
        raise e
    finally:
        conn.close()

def listOfPatients() -> list[Patient]:
    conn = connect()
    try:
        cursor = conn.execute(
            """
            SELECT patient_id, patient_name, patient_email, patient_dob, patient_is_male FROM patients
            """
        )
        rows = cursor.fetchall()
        patients = []
        for row in rows:
            patient = Patient()
            patient.patient_id = row[0]
            patient.patient_name = row[1]
            patient.patient_email = row[2]
            patient.patient_dob = row[3]
            patient.patient_is_male = row[4]
            patients.append(patient)
        return patients
    except sqlite3.Error as e:
        print(f"SQLite error: {e}")
        raise e
    finally:
        conn.close()

def listOfDoctors() -> list[Doctor]:
    conn = connect()
    try:
        cursor = conn.execute(
            """
            SELECT doctor_id, doctor_name, doctor_email, doctor_dob, doctor_is_male, doctor_salary FROM doctors
            """
        )
        rows = cursor.fetchall()
        doctors = []
        for row in rows:
            doctor = Doctor()
            doctor.doctor_id = row[0]
            doctor.doctor_name = row[1]
            doctor.doctor_email = row[2]
            doctor.doctor_dob = row[3]
            doctor.doctor_is_male = row[4]
            doctor.doctor_salary = row[5]
            doctors.append(doctor)
        return doctors
    except sqlite3.Error as e:
        print(f"SQLite error: {e}")
        raise e
    finally:
        conn.close()

def isCorrectFormat(dateString) -> bool :
    if len(dateString) != 10:
        return False
    try:
        date.fromisoformat(dateString)
        return True
    except ValueError:
        return False

def clearDatabase():
    try:
        destroyDB()
        initDB()

    except sqlite3.Error as e:
        print(f"SQLite error: {e}")
        return
