-- 快速添加测试用户SQL脚本
-- 如果使用Navicat等工具，可以直接运行此脚本

USE community_health;

-- 删除现有用户（如果有）
DELETE FROM users;

-- 添加测试用户
INSERT INTO users (username, password, name, role, department, title, phone, email, status) VALUES
('admin', 'admin123', '系统管理员', 'admin', '管理处', '管理员', '13800000001', 'admin@example.com', 'active'),
('doctor1', 'doctor123', '张医生', 'doctor', '内科', '主任医师', '13800000002', 'doctor1@example.com', 'active'),
('doctor2', 'doctor123', '李医生', 'doctor', '外科', '副主任医师', '13800000003', 'doctor2@example.com', 'active'),
('nurse1', 'nurse123', '王护士', 'nurse', '护理部', '护士长', '13800000004', 'nurse1@example.com', 'active');

-- 查看添加的用户
SELECT user_id, username, name, role, department FROM users;
