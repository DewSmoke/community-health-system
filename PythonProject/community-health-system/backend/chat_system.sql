-- 在线咨询聊天功能数据库扩展

-- 1. 创建聊天消息表
CREATE TABLE IF NOT EXISTS chat_messages (
    message_id INT AUTO_INCREMENT PRIMARY KEY,
    consultation_id INT NOT NULL,
    sender_id INT NOT NULL,
    sender_type VARCHAR(20) NOT NULL COMMENT 'resident 或 doctor',
    message_content TEXT NOT NULL,
    message_type VARCHAR(20) DEFAULT 'text' COMMENT 'text, image, file',
    is_read TINYINT(1) DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (consultation_id) REFERENCES consultations(consultation_id) ON DELETE CASCADE,
    INDEX idx_consultation (consultation_id),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2. 创建医生值班表
CREATE TABLE IF NOT EXISTS doctor_schedules (
    schedule_id INT AUTO_INCREMENT PRIMARY KEY,
    doctor_id INT NOT NULL,
    schedule_date DATE NOT NULL,
    shift VARCHAR(20) NOT NULL COMMENT 'morning: 上午, afternoon: 下午, evening: 晚上',
    status VARCHAR(20) DEFAULT 'scheduled' COMMENT 'scheduled, in_progress, completed',
    max_consultations INT DEFAULT 10,
    current_consultations INT DEFAULT 0,
    notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (doctor_id) REFERENCES users(user_id),
    UNIQUE KEY unique_doctor_schedule (doctor_id, schedule_date, shift)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 3. 修改consultations表，添加更多状态
ALTER TABLE consultations
    MODIFY COLUMN status VARCHAR(20) DEFAULT 'pending' COMMENT 'pending: 待接诊, chatting: 对话中, answered: 已结束, cancelled: 已取消';

-- 4. 添加咨询会话结束时间
ALTER TABLE consultations
    ADD COLUMN closed_at DATETIME NULL COMMENT '会话结束时间';

-- 5. 插入一些测试的医生值班数据
INSERT INTO doctor_schedules (doctor_id, schedule_date, shift, max_consultations, notes) VALUES
(2, CURDATE(), 'morning', 10, '张医生上午值班'),
(2, CURDATE(), 'afternoon', 10, '张医生下午值班'),
(3, CURDATE(), 'morning', 8, '李医生上午值班'),
(3, CURDATE(), 'evening', 8, '李医生晚上值班');

-- 更新明天的值班
INSERT INTO doctor_schedules (doctor_id, schedule_date, shift, max_consultations, notes) VALUES
(2, DATE_ADD(CURDATE(), INTERVAL 1 DAY), 'morning', 10, '张医生上午值班'),
(3, DATE_ADD(CURDATE(), INTERVAL 1 DAY), 'afternoon', 10, '李医生下午值班');

-- 6. 为现有咨询记录添加一些测试消息
-- 注意：这需要根据实际的consultation_id来插入
-- INSERT INTO chat_messages (consultation_id, sender_id, sender_type, message_content) VALUES
-- (1, 1, 'resident', '医生您好，我最近血压有点高，应该注意什么？'),
-- (1, 2, 'doctor', '您好，请问您的血压值是多少？最近有量过吗？'),
-- (1, 1, 'resident', '收缩压145，舒张压95'),
-- (1, 2, 'doctor', '这个血压确实偏高了。建议您：1. 低盐饮食 2. 适量运动 3. 保持心情愉快 4. 定期监测血压');
