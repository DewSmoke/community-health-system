-- 为预约表添加时间段字段
ALTER TABLE doctor_appointments
ADD COLUMN time_slot VARCHAR(20) COMMENT 'morning, afternoon, evening';

-- 创建医生工作时间段表
CREATE TABLE IF NOT EXISTS doctor_work_schedules (
    schedule_id INT AUTO_INCREMENT PRIMARY KEY,
    doctor_id INT NOT NULL,
    day_of_week INT NOT NULL COMMENT '1-7 代表周一到周日',
    time_slot VARCHAR(20) NOT NULL COMMENT 'morning, afternoon, evening',
    max_appointments INT DEFAULT 5,
    is_active TINYINT(1) DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (doctor_id) REFERENCES users(user_id),
    UNIQUE KEY unique_doctor_schedule (doctor_id, day_of_week, time_slot)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 创建预约提醒表
CREATE TABLE IF NOT EXISTS appointment_reminders (
    reminder_id INT AUTO_INCREMENT PRIMARY KEY,
    appointment_id INT NOT NULL,
    reminder_type VARCHAR(20) DEFAULT 'one_day_before' COMMENT 'one_day_before, two_hours_before',
    is_sent TINYINT(1) DEFAULT 0,
    sent_at DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (appointment_id) REFERENCES doctor_appointments(appointment_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 插入示例工作时间段数据（医生ID 2和3）
INSERT INTO doctor_work_schedules (doctor_id, day_of_week, time_slot, max_appointments) VALUES
-- 张医生的工作时间
(2, 1, 'morning', 8),
(2, 1, 'afternoon', 8),
(2, 2, 'morning', 8),
(2, 2, 'afternoon', 8),
(2, 3, 'morning', 8),
(2, 3, 'afternoon', 8),
(2, 4, 'morning', 8),
(2, 4, 'afternoon', 8),
(2, 5, 'morning', 8),
(2, 5, 'afternoon', 8),
-- 李医生的工作时间
(3, 1, 'afternoon', 6),
(3, 1, 'evening', 6),
(3, 2, 'afternoon', 6),
(3, 2, 'evening', 6),
(3, 3, 'afternoon', 6),
(3, 3, 'evening', 6),
(3, 4, 'afternoon', 6),
(3, 4, 'evening', 6),
(3, 5, 'afternoon', 6),
(3, 5, 'evening', 6);
