# Handles Patients
from database import connect

class Patient:
    patient_id: int
    patient_name: str
    patient_email: str
    patient_dob: str
    patient_is_male: bool
    def print(self):
        print(f"Patient id: {self.patient_id} Name: {self.patient_name} Email: {self.patient_email} Date of birth: {self.patient_dob} Is Male: {self.patient_is_male}")


def insertPatient(patient : Patient) -> Patient:
    Patient()

    if DEBUG:
        print("inserting patient...")

    conn = connect()
    try:

        cursor = conn.execute(
            """
            INSERT INTO patients (patient_name, patient_email, patient_dob, patient_is_male)
            VALUES (?, ?, ?, ?)
            """,
            (patient.patient_name, patient.patient_email, patient.patient_dob, patient.patient_is_male),
        )

        newPatientID = cursor.lastrowid
        patient.patient_id = newPatientID
        conn.commit()

        if DEBUG:
            print("new patient id: ", patient.patient_id)
        
        return patient

    except sqlite3.Error as e:
        print(f"SQLite error: {e}")
        raise e
    finally:
        conn.close()

def updatePatient(patient: Patient) -> Patient:
    if patient.patient_id is None:
        raise ValueError("patient id is None")
    conn = connect()
    try:
        if patient.patient_name is not None:
            if DEBUG:
                print("Updating patient name...")
            
            cursor = conn.execute(
                """
                UPDATE patients SET patient_name = ? WHERE patient_id = ?
                """,
                (patient.patient_name, patient.patient_id),
            )
        if patient.patient_email is not None:
            cursor = conn.execute(
                """
                UPDATE patients SET patient_email = ? WHERE patient_id = ?
                """,
                (patient.patient_email, patient.patient_id),
            )
        if patient.patient_dob is not None:
            cursor = conn.execute(
                """
                UPDATE patients SET patient_dob = ? WHERE patient_id = ?
                """,
                (patient.patient_dob, patient.patient_id),
            )
        if patient.patient_is_male is not None:
            cursor = conn.execute(
                """
                UPDATE patients SET patient_is_male = ? WHERE patient_id = ?
                """,
                (patient.patient_is_male, patient.patient_id),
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

def grabPatient(patientID : int) -> Patient:
    conn = connect()
    try:
        cursor = conn.execute(
            """
            SELECT patient_name, patient_email, patient_dob, patient_is_male FROM patients WHERE patient_id = ?
            """,
            (patientID,),
        )
        row = cursor.fetchone()
        if row is None:
            raise sqlite3.IntegrityError("This patient ID is not valid.")
        else:
            patient = Patient()
            patient.patient_id = patientID
            patient.patient_name = row[0]
            patient.patient_email = row[1]
            patient.patient_dob = row[2]
            patient.patient_is_male = row[3]
            return patient
    except sqlite3.Error as e:
        print(f"SQLite error: {e}")
        raise e
    finally:
        conn.close()

def patientExists(patientID : int) -> bool:
    conn = connect()
    try:
        cursor = conn.execute(
            """SELECT 1 FROM patients WHERE patient_id = ? LIMIT 1""", (patientID,),
        )
        return (cursor.fetchone() is not None)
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