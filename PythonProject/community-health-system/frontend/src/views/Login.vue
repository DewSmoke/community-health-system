<template>
  <div class="login-container">
    <div class="login-background">
      <div class="background-shape shape-1"></div>
      <div class="background-shape shape-2"></div>
      <div class="background-shape shape-3"></div>
    </div>

    <div class="login-content">
      <el-card class="login-card">
        <div class="card-header">
          <div class="logo-wrapper">
            <el-icon class="logo-icon" :size="48"><Promotion /></el-icon>
          </div>
          <h1 class="system-title">社区健康管理系统</h1>
          <p class="system-subtitle">Community Health Management System</p>
          <p class="system-slogan">社区健康，用心守护</p>
        </div>

        <el-form :model="loginForm" :rules="rules" ref="loginFormRef" class="login-form">
          <el-form-item prop="username">
            <el-input
              v-model="loginForm.username"
              placeholder="请输入用户名"
              size="large"
              clearable
            >
              <template #prefix>
                <el-icon><User /></el-icon>
              </template>
            </el-input>
          </el-form-item>

          <el-form-item prop="password">
            <el-input
              v-model="loginForm.password"
              type="password"
              placeholder="请输入密码"
              size="large"
              show-password
            >
              <template #prefix>
                <el-icon><Lock /></el-icon>
              </template>
            </el-input>
          </el-form-item>

          <el-form-item prop="role">
            <el-select
              v-model="loginForm.role"
              placeholder="请选择角色"
              size="large"
              style="width: 100%;"
            >
              <template #prefix>
                <el-icon><Avatar /></el-icon>
              </template>
              <el-option label="管理员" value="admin">
                <span style="display: flex; align-items: center; gap: 8px;">
                  <el-icon><Setting /></el-icon>
                  <span>管理员</span>
                </span>
              </el-option>
              <el-option label="医生" value="doctor">
                <span style="display: flex; align-items: center; gap: 8px;">
                  <el-icon><FirstAidKit /></el-icon>
                  <span>医生</span>
                </span>
              </el-option>
              <el-option label="护士" value="nurse">
                <span style="display: flex; align-items: center; gap: 8px;">
                  <el-icon><DocumentChecked /></el-icon>
                  <span>护士</span>
                </span>
              </el-option>
            </el-select>
          </el-form-item>

          <el-form-item>
            <el-button
              type="primary"
              @click="handleLogin"
              size="large"
              style="width: 100%;"
              :loading="loading"
            >
              <span v-if="!loading">登录系统</span>
              <span v-else>登录中...</span>
            </el-button>
          </el-form-item>
        </el-form>

        <el-divider class="divider">快速登录</el-divider>

        <div class="demo-accounts">
          <div class="account-item" @click="quickLogin('admin', 'admin123', 'admin')">
            <el-icon class="account-icon admin"><Setting /></el-icon>
            <div class="account-info">
              <span class="account-role">管理员</span>
              <span class="account-detail">admin / admin123</span>
            </div>
          </div>
          <div class="account-item" @click="quickLogin('doctor1', 'doctor123', 'doctor')">
            <el-icon class="account-icon doctor"><FirstAidKit /></el-icon>
            <div class="account-info">
              <span class="account-role">医生</span>
              <span class="account-detail">doctor1 / doctor123</span>
            </div>
          </div>
          <div class="account-item" @click="quickLogin('nurse1', 'nurse123', 'nurse')">
            <el-icon class="account-icon nurse"><DocumentChecked /></el-icon>
            <div class="account-info">
              <span class="account-role">护士</span>
              <span class="account-detail">nurse1 / nurse123</span>
            </div>
          </div>
        </div>
      </el-card>

      <div class="login-footer">
        <p>© 2026 社区健康管理系统 · 让健康触手可及</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { userApi } from '../api'

const router = useRouter()
const loginFormRef = ref(null)
const loading = ref(false)

const loginForm = reactive({
  username: '',
  password: '',
  role: ''
})

const rules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' }
  ],
  role: [
    { required: true, message: '请选择角色', trigger: 'change' }
  ]
}

const handleLogin = async () => {
  if (!loginFormRef.value) return

  await loginFormRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        const res = await userApi.login(loginForm)
        if (res.data.code === 200) {
          localStorage.setItem('user', JSON.stringify(res.data.data))
          ElMessage.success('登录成功')
          router.push('/dashboard')
        } else {
          ElMessage.error(res.data.message || '登录失败')
        }
      } catch (error) {
        ElMessage.error('登录失败，请检查用户名和密码')
      } finally {
        loading.value = false
      }
    }
  })
}

const quickLogin = (username, password, role) => {
  loginForm.username = username
  loginForm.password = password
  loginForm.role = role
  handleLogin()
}
</script>

<style scoped>
.login-container {
  position: relative;
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #10B981 0%, #3B82F6 100%);
  overflow: hidden;
}

.login-background {
  position: absolute;
  width: 100%;
  height: 100%;
  overflow: hidden;
}

.background-shape {
  position: absolute;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(100px);
}

.shape-1 {
  width: 600px;
  height: 600px;
  top: -200px;
  right: -100px;
  animation: float 20s infinite ease-in-out;
}

.shape-2 {
  width: 400px;
  height: 400px;
  bottom: -100px;
  left: -50px;
  animation: float 15s infinite ease-in-out reverse;
}

.shape-3 {
  width: 300px;
  height: 300px;
  top: 50%;
  left: 10%;
  animation: float 18s infinite ease-in-out;
}

@keyframes float {
  0%, 100% {
    transform: translateY(0) translateX(0);
  }
  50% {
    transform: translateY(-30px) translateX(30px);
  }
}

.login-content {
  position: relative;
  z-index: 1;
  width: 100%;
  max-width: 480px;
  padding: var(--spacing-lg);
  animation: health-fade-in 0.5s ease-out;
}

.login-card {
  border-radius: var(--radius-xl);
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
  border: 1px solid rgba(255, 255, 255, 0.2);
  backdrop-filter: blur(10px);
  background: rgba(255, 255, 255, 0.98);
  padding: var(--spacing-2xl) var(--spacing-xl);
}

.card-header {
  text-align: center;
  margin-bottom: var(--spacing-xl);
}

.logo-wrapper {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 80px;
  height: 80px;
  border-radius: var(--radius-xl);
  background: linear-gradient(135deg, var(--color-primary) 0%, var(--color-primary-dark) 100%);
  box-shadow: 0 8px 24px rgba(16, 185, 129, 0.3);
  margin-bottom: var(--spacing-lg);
}

.logo-icon {
  color: white;
  font-size: 48px;
}

.system-title {
  font-size: var(--font-size-3xl);
  font-weight: var(--font-weight-bold);
  color: var(--color-text-primary);
  margin: 0 0 var(--spacing-sm) 0;
  line-height: var(--line-height-tight);
}

.system-subtitle {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  margin: 0 0 var(--spacing-md) 0;
  letter-spacing: 0.5px;
  text-transform: uppercase;
}

.system-slogan {
  font-size: var(--font-size-base);
  color: var(--color-primary);
  font-weight: var(--font-weight-medium);
  margin: 0;
}

.login-form {
  margin-bottom: var(--spacing-lg);
}

.login-form :deep(.el-form-item) {
  margin-bottom: var(--spacing-lg);
}

.login-form :deep(.el-input__wrapper) {
  border-radius: var(--radius-md);
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
  transition: all var(--transition-fast);
  padding: 12px 16px;
}

.login-form :deep(.el-input__wrapper):hover {
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.12);
}

.login-form :deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 0 0 3px var(--color-primary-bg);
  border-color: var(--color-primary);
}

.login-form :deep(.el-select .el-input__wrapper) {
  padding: 12px 16px;
}

.login-form :deep(.el-button--primary) {
  height: 48px;
  border-radius: var(--radius-md);
  background: var(--color-primary);
  border: none;
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-medium);
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
  transition: all var(--transition-fast);
}

.login-form :deep(.el-button--primary):hover {
  background: var(--color-primary-dark);
  box-shadow: 0 6px 16px rgba(16, 185, 129, 0.4);
  transform: translateY(-2px);
}

.login-form :deep(.el-button--primary):active {
  transform: translateY(0);
}

.divider {
  margin: var(--spacing-xl) 0 var(--spacing-lg) 0;
}

.divider :deep(.el-divider__text) {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  background: white;
  padding: 0 var(--spacing-md);
}

.demo-accounts {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-sm);
}

.account-item {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
  padding: var(--spacing-md);
  background: var(--color-gray-50);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all var(--transition-fast);
  border: 1px solid transparent;
}

.account-item:hover {
  background: var(--color-primary-bg);
  border-color: var(--color-primary);
  transform: translateX(4px);
}

.account-icon {
  width: 40px;
  height: 40px;
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  color: white;
}

.account-icon.admin {
  background: linear-gradient(135deg, #F59E0B 0%, #D97706 100%);
}

.account-icon.doctor {
  background: linear-gradient(135deg, #10B981 0%, #059669 100%);
}

.account-icon.nurse {
  background: linear-gradient(135deg, #3B82F6 0%, #2563EB 100%);
}

.account-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.account-role {
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-primary);
}

.account-detail {
  font-size: var(--font-size-xs);
  color: var(--color-text-secondary);
}

.login-footer {
  text-align: center;
  margin-top: var(--spacing-xl);
  color: white;
  font-size: var(--font-size-sm);
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.1);
}

.login-footer p {
  margin: 0;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .login-content {
    max-width: 100%;
    padding: var(--spacing-md);
  }

  .login-card {
    padding: var(--spacing-xl) var(--spacing-lg);
  }

  .system-title {
    font-size: var(--font-size-2xl);
  }

  .background-shape {
    display: none;
  }
}
</style>
