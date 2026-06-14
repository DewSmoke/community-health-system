PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    uid INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    name TEXT,
    role TEXT NOT NULL CHECK(role IN ('admin', 'doctor', 'nurse')),
    phone TEXT,
    email TEXT,
    department TEXT,
    title TEXT,
    status TEXT DEFAULT 'active',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS residents (
    resident_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    gender TEXT NOT NULL,
    age INTEGER NOT NULL,
    id_card TEXT UNIQUE,
    phone TEXT,
    address TEXT,
    emergency_contact TEXT,
    emergency_phone TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS health (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    resident_name TEXT NOT NULL,
    age INTEGER NOT NULL,
    gender TEXT NOT NULL,
    blood_pressure TEXT,
    blood_sugar REAL,
    heart_rate INTEGER,
    height REAL,
    weight REAL,
    check_date TEXT NOT NULL,
    health_state TEXT,
    address TEXT,
    notes TEXT
);

CREATE TABLE IF NOT EXISTS health_check_records (
    check_id INTEGER PRIMARY KEY AUTOINCREMENT,
    resident_id INTEGER NOT NULL,
    operator_id INTEGER,
    blood_pressure_systolic REAL,
    blood_pressure_diastolic REAL,
    blood_sugar REAL,
    temperature REAL,
    heart_rate INTEGER,
    check_date TEXT DEFAULT CURRENT_TIMESTAMP,
    notes TEXT,
    FOREIGN KEY (resident_id) REFERENCES residents(resident_id) ON DELETE CASCADE,
    FOREIGN KEY (operator_id) REFERENCES users(uid)
);

CREATE TABLE IF NOT EXISTS medical_histories (
    history_id INTEGER PRIMARY KEY AUTOINCREMENT,
    resident_id INTEGER NOT NULL,
    disease_name TEXT NOT NULL,
    diagnosis_date TEXT,
    treatment TEXT,
    status TEXT DEFAULT 'active',
    notes TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (resident_id) REFERENCES residents(resident_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS doctor_appointments (
    appointment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    resident_id INTEGER NOT NULL,
    doctor_id INTEGER NOT NULL,
    appointment_date TEXT NOT NULL,
    reason TEXT,
    status TEXT DEFAULT 'pending',
    notes TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (resident_id) REFERENCES residents(resident_id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES users(uid)
);

CREATE TABLE IF NOT EXISTS consultations (
    consultation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    resident_id INTEGER NOT NULL,
    doctor_id INTEGER NOT NULL,
    question TEXT NOT NULL,
    answer TEXT,
    status TEXT DEFAULT 'pending',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    answered_at TEXT,
    FOREIGN KEY (resident_id) REFERENCES residents(resident_id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES users(uid)
);

CREATE TABLE IF NOT EXISTS medicines (
    medicine_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT,
    specification TEXT,
    manufacturer TEXT,
    indications TEXT,
    dosage TEXT,
    contraindications TEXT,
    side_effects TEXT,
    storage TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS health_knowledge (
    knowledge_id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    category TEXT,
    content TEXT NOT NULL,
    author_id INTEGER,
    publish_date TEXT DEFAULT CURRENT_TIMESTAMP,
    status TEXT DEFAULT 'published',
    views INTEGER DEFAULT 0,
    FOREIGN KEY (author_id) REFERENCES users(uid)
);

INSERT OR IGNORE INTO users (username, password, name, role, department, title) VALUES
('admin', 'admin123', '系统管理员', 'admin', '管理处', '管理员'),
('doctor1', 'doctor123', '张医生', 'doctor', '内科', '主任医师'),
('nurse1', 'nurse123', '王护士', 'nurse', '护理部', '护士长');

INSERT OR IGNORE INTO residents (name, gender, age, id_card, phone, address, emergency_contact, emergency_phone) VALUES
('张三', '男', 65, '110101195801011234', '13800138001', '朝阳区幸福社区1号楼', '张小明', '13800138002'),
('李四', '女', 72, '110101195101011235', '13800138003', '朝阳区幸福社区2号楼', '李小红', '13800138004');

INSERT OR IGNORE INTO health (resident_name, age, gender, blood_pressure, blood_sugar, heart_rate, height, weight, check_date, health_state, address, notes) VALUES
('张三', 65, '男', '145/95', 7.2, 78, 170.0, 68.0, '2026-05-01', '血压偏高', '朝阳区幸福社区1号楼', '建议复查'),
('李四', 72, '女', '130/85', 5.8, 82, 160.0, 60.0, '2026-05-05', '指标正常', '朝阳区幸福社区2号楼', '继续保持');
