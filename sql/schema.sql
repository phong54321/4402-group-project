CREATE TABLE IF NOT EXISTS patients (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    dob TEXT NOT NULL CHECK (dob IS date(dob)), -- that check is to enforce YYYY-MM-DD format
    is_male INTEGER NOT NULL DEFAULT 0 CHECK (is_male IN (0, 1))
);

CREATE TABLE IF NOT EXISTS doctors (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    dob TEXT NOT NULL CHECK (dob IS date(dob)),
    is_male INTEGER NOT NULL DEFAULT 0 CHECK (is_male IN (0, 1)),
    salary INTEGER NOT NULL CHECK (salary >= 0),
    dept_name TEXT NOT NULL REFERENCES depts(dept_name),
    building_wing TEXT NOT NULL,
    room_number INTEGER NOT NULL,

    FOREIGN KEY (building_wing, room_number) REFERENCES rooms(wing_name, room_number)
);

CREATE TABLE IF NOT EXISTS depts (
    dept_name TEXT PRIMARY KEY NOT NULL,
    building_wing TEXT NOT NULL REFERENCES building_wings(wing_name),
    budget INTEGER NOT NULL CHECK (budget >= 0)
);

CREATE TABLE IF NOT EXISTS building_wings (
    wing_name TEXT PRIMARY KEY NOT NULL
);

CREATE TABLE IF NOT EXISTS rooms (
    wing_name TEXT NOT NULL REFERENCES building_wings(wing_name) ON DELETE CASCADE,
    room_number INTEGER NOT NULL CHECK (room_number > 0),

    PRIMARY KEY (wing_name, room_number)
);

CREATE TABLE IF NOT EXISTS appointments (
    appt_id INTEGER PRIMARY KEY,
    date TEXT NOT NULL CHECK (date IS date(date)),
    time_start TEXT CHECK (time(time_start) IS NOT NULL),
    time_end TEXT CHECK (time(time_end) IS NOT NULL),
    checked_in INTEGER NOT NULL DEFAULT 0 CHECK (checked_in IN (0, 1)),
    checked_out INTEGER NOT NULL DEFAULT 0 CHECK (checked_out IN (0, 1)),
    reason_for_visit TEXT NOT NULL,
    doc_id INTEGER NOT NULL REFERENCES doctors(id) ON DELETE CASCADE, -- on delete: if a doctor is deleted, delete this row too
    pat_id INTEGER NOT NULL REFERENCES patients(id) ON DELETE CASCADE, -- on delete: if a patient is deleted, delete this row too

    CHECK (time(time_end) > time(time_start)),
    CHECK (checked_out <= checked_in)
);

CREATE TABLE IF NOT EXISTS files (
    file_id INTEGER PRIMARY KEY,
    pat_id INTEGER NOT NULL REFERENCES patients(id) ON DELETE CASCADE, -- If a patient is deleted, all their files become lost. So be careful deleting patients
    title TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS records (
    record_id INTEGER PRIMARY KEY,
    file_id INTEGER NOT NULL REFERENCES files(file_id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    date TEXT NOT NULL CHECK (date IS date(date)),
    time_created TEXT CHECK (time(time_created) IS NOT NULL),
    summary TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS bills (
    bill_id INTEGER PRIMARY KEY,
    record_id INTEGER NOT NULL REFERENCES records(record_id) ON DELETE CASCADE,
    amount INTEGER NOT NULL CHECK (amount > 0),
    paid INTEGER NOT NULL DEFAULT 0 CHECK (paid IN (0, 1))
);

CREATE TABLE IF NOT EXISTS appts_in_records (
    appt_id INTEGER PRIMARY KEY REFERENCES appointments(appt_id) ON DELETE CASCADE,
    record_id INTEGER NOT NULL REFERENCES records(record_id) ON DELETE CASCADE
);