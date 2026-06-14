<template>
  <div v-if="$route.path === '/login'">
    <router-view />
  </div>
  <el-container v-else style="height: 100vh;">
    <el-header style="background-color: #409EFF; color: white; display: flex; align-items: center; justify-content: space-between;">
      <h2 style="margin: 0;">社区健康检测管理信息系统</h2>
      <div style="display: flex; align-items: center; gap: 15px;">
        <span>{{ currentUser?.name }} ({{ getRoleLabel(currentUser?.role) }})</span>
        <el-button type="danger" size="small" @click="handleLogout">退出登录</el-button>
      </div>
    </el-header>
    <el-container>
      <el-aside width="200px" style="background-color: #f5f5f5;">
        <el-menu :default-active="$route.path" router>
          <el-menu-item index="/dashboard">
            <el-icon><HomeFilled /></el-icon>
            <span>首页</span>
          </el-menu-item>
          <el-menu-item index="/residents">
            <el-icon><User /></el-icon>
            <span>居民档案管理</span>
          </el-menu-item>
          <el-menu-item index="/health-checks">
            <el-icon><Monitor /></el-icon>
            <span>日常健康检测</span>
          </el-menu-item>
          <el-menu-item index="/appointments">
            <el-icon><Calendar /></el-icon>
            <span>医生预约随访</span>
          </el-menu-item>
          <el-menu-item index="/statistics">
            <el-icon><DataAnalysis /></el-icon>
            <span>健康数据统计</span>
          </el-menu-item>
          <el-menu-item index="/alerts">
            <el-icon><Warning /></el-icon>
            <span>健康指标提醒</span>
          </el-menu-item>
          <el-menu-item index="/health-knowledge">
            <el-icon><Reading /></el-icon>
            <span>健康知识发布</span>
          </el-menu-item>
          <el-menu-item index="/consultations">
            <el-icon><ChatDotRound /></el-icon>
            <span>线上坐诊咨询</span>
          </el-menu-item>
          <el-menu-item index="/medicines">
            <el-icon><FirstAidKit /></el-icon>
            <span>药品常识查询</span>
          </el-menu-item>
        </el-menu>
      </el-aside>
      <el-main>
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()
const currentUser = ref(null)

onMounted(() => {
  const userStr = localStorage.getItem('user')
  if (userStr) {
    currentUser.value = JSON.parse(userStr)
  }
})

const getRoleLabel = (role) => {
  const roleMap = {
    'admin': '管理员',
    'doctor': '医生',
    'nurse': '护士'
  }
  return roleMap[role] || role
}

const handleLogout = () => {
  ElMessageBox.confirm('确定要退出登录吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(() => {
    localStorage.removeItem('user')
    ElMessage.success('已退出登录')
    router.push('/login')
  }).catch(() => {})
}
</script>

<style>
body {
  margin: 0;
  padding: 0;
  font-family: Arial, sans-serif;
}
</style>
