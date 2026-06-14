CREATE DATABASE IF NOT EXISTS community_health DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE community_health;

CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(100) NOT NULL,
    name VARCHAR(50) NOT NULL,
    role VARCHAR(20) NOT NULL COMMENT 'admin/doctor/nurse',
    phone VARCHAR(20),
    email VARCHAR(100),
    department VARCHAR(100),
    title VARCHAR(50),
    status VARCHAR(20) DEFAULT 'active',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS residents (
    resident_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    gender VARCHAR(10) NOT NULL,
    age INT NOT NULL,
    id_card VARCHAR(18) UNIQUE NOT NULL,
    phone VARCHAR(20) NOT NULL,
    address VARCHAR(200),
    emergency_contact VARCHAR(50),
    emergency_phone VARCHAR(20),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS health_check_records (
    check_id INT AUTO_INCREMENT PRIMARY KEY,
    resident_id INT NOT NULL,
    operator_id INT,
    blood_pressure_systolic FLOAT COMMENT '收缩压',
    blood_pressure_diastolic FLOAT COMMENT '舒张压',
    blood_sugar FLOAT COMMENT '血糖',
    temperature FLOAT COMMENT '体温',
    heart_rate INT COMMENT '心率',
    check_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    notes TEXT,
    FOREIGN KEY (resident_id) REFERENCES residents(resident_id) ON DELETE CASCADE,
    FOREIGN KEY (operator_id) REFERENCES users(user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS medical_histories (
    history_id INT AUTO_INCREMENT PRIMARY KEY,
    resident_id INT NOT NULL,
    disease_name VARCHAR(100) NOT NULL,
    diagnosis_date DATE,
    treatment TEXT,
    status VARCHAR(20) DEFAULT 'active',
    notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (resident_id) REFERENCES residents(resident_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS doctor_appointments (
    appointment_id INT AUTO_INCREMENT PRIMARY KEY,
    resident_id INT NOT NULL,
    doctor_id INT NOT NULL,
    appointment_date DATETIME NOT NULL,
    reason VARCHAR(200),
    status VARCHAR(20) DEFAULT 'pending' COMMENT 'pending/completed/cancelled',
    notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (resident_id) REFERENCES residents(resident_id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES users(user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS consultations (
    consultation_id INT AUTO_INCREMENT PRIMARY KEY,
    resident_id INT NOT NULL,
    doctor_id INT NOT NULL,
    question TEXT NOT NULL,
    answer TEXT,
    status VARCHAR(20) DEFAULT 'pending' COMMENT 'pending/answered',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    answered_at DATETIME,
    FOREIGN KEY (resident_id) REFERENCES residents(resident_id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES users(user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS medicines (
    medicine_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    category VARCHAR(50),
    specification VARCHAR(100),
    manufacturer VARCHAR(100),
    indications TEXT COMMENT '适应症',
    dosage TEXT COMMENT '用法用量',
    contraindications TEXT COMMENT '禁忌',
    side_effects TEXT COMMENT '副作用',
    storage VARCHAR(200) COMMENT '储存方法',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS health_knowledge (
    knowledge_id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    category VARCHAR(50),
    content TEXT NOT NULL,
    author_id INT,
    publish_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'published' COMMENT 'published/draft',
    views INT DEFAULT 0,
    FOREIGN KEY (author_id) REFERENCES users(user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO users (username, password, name, role, department, title) VALUES
('admin', 'admin123', '系统管理员', 'admin', '管理处', '管理员'),
('doctor1', 'doctor123', '张医生', 'doctor', '内科', '主任医师'),
('doctor2', 'doctor123', '李医生', 'doctor', '外科', '副主任医师'),
('nurse1', 'nurse123', '王护士', 'nurse', '护理部', '护士长');

INSERT INTO residents (name, gender, age, id_card, phone, address, emergency_contact, emergency_phone) VALUES
('张三', '男', 65, '110101195801011234', '13800138001', '朝阳区幸福社区1号楼', '张小明', '13800138002'),
('李四', '女', 72, '110101195101011235', '13800138003', '朝阳区幸福社区2号楼', '李小红', '13800138004'),
('王五', '男', 58, '110101196501011236', '13800138005', '朝阳区健康社区3号楼', '王小刚', '13800138006'),
('赵六', '女', 45, '110101197801011237', '13800138007', '朝阳区平安社区4号楼', '赵小强', '13800138008'),
('孙七', '男', 80, '110101194301011238', '13800138009', '朝阳区长寿社区5号楼', '孙小明', '13800138010');

INSERT INTO health_check_records (resident_id, operator_id, blood_pressure_systolic, blood_pressure_diastolic, blood_sugar, temperature, heart_rate, notes) VALUES
(1, 4, 145, 95, 7.2, 36.5, 78, '血压偏高，建议复查'),
(2, 4, 130, 85, 5.8, 36.8, 82, '指标正常'),
(3, 4, 120, 80, 5.2, 37.5, 88, '体温略高'),
(4, 4, 110, 70, 4.5, 36.6, 72, '一切正常'),
(5, 4, 155, 100, 8.5, 36.4, 95, '血压血糖均偏高');

INSERT INTO medical_histories (resident_id, disease_name, diagnosis_date, treatment, status, notes) VALUES
(1, '高血压', '2020-03-15', '服用降压药，定期监测', 'active', '需长期服药'),
(2, '糖尿病', '2019-08-20', '控制饮食，注射胰岛素', 'active', '定期复查血糖'),
(5, '冠心病', '2018-05-10', '药物治疗，注意休息', 'active', '避免剧烈运动');

INSERT INTO doctor_appointments (resident_id, doctor_id, appointment_date, reason, status, notes) VALUES
(1, 2, '2026-06-01 09:00:00', '血压复查', 'pending', ''),
(2, 3, '2026-06-02 10:00:00', '血糖检测', 'pending', ''),
(5, 2, '2026-06-03 14:00:00', '心脏检查', 'pending', '需带心电图报告');

INSERT INTO medicines (name, category, specification, manufacturer, indications, dosage, contraindications, side_effects, storage) VALUES
('氨氯地平片', '降压药', '5mg*14片', '辉瑞制药', '高血压、心绞痛', '口服，一次5mg，一日一次', '对氨氯地平过敏者禁用', '头痛、水肿、乏力', '密封，阴凉干燥处保存'),
('二甲双胍片', '降糖药', '500mg*20片', '中美上海施贵宝', '2型糖尿病', '口服，一次500mg，一日2-3次', '严重肾功能不全者禁用', '恶心、呕吐、腹泻', '密封保存'),
('阿司匹林肠溶片', '抗血小板药', '100mg*30片', '拜耳医药', '预防心脑血管疾病', '口服，一次100mg，一日一次', '活动性溃疡患者禁用', '胃肠道不适、出血倾向', '密封，干燥处保存'),
('布洛芬缓释胶囊', '解热镇痛药', '0.3g*20粒', '中美天津史克', '发热、头痛、关节痛', '口服，一次0.3g，一日2次', '对布洛芬过敏者禁用', '胃肠道不适、头晕', '密封保存');

INSERT INTO health_knowledge (title, category, content, author_id, views) VALUES
('高血压日常注意事项', '慢性病防治', '高血压患者应注意：1.低盐低脂饮食；2.规律运动；3.按时服药；4.定期监测血压；5.保持心情愉快。', 2, 156),
('糖尿病饮食指南', '慢性病防治', '糖尿病患者饮食原则：1.控制总热量；2.均衡营养；3.少食多餐；4.多吃蔬菜；5.限制甜食和水果摄入量。', 2, 203),
('夏季防暑降温小知识', '季节性健康', '夏季高温天气注意事项：1.多喝水；2.避免高温时段外出；3.穿宽松透气衣物；4.注意饮食卫生；5.备好防暑药品。', 3, 89),
('老年人运动建议', '健康生活方式', '适合老年人的运动：1.散步；2.太极拳；3.广场舞；4.游泳。运动强度应适中，循序渐进，运动前做好热身。', 2, 178);
