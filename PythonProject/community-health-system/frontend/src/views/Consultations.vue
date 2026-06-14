<template>
  <div class="consultations-page">
    <h2>医生线上坐诊</h2>

    <!-- 个性化欢迎信息 -->
    <el-alert
      :title="welcomeMessage"
      :type="currentUserRole === 'doctor' ? 'success' : 'info'"
      :closable="false"
      style="margin-bottom: 20px;"
    >
      <template #default>
        <div v-if="currentUserRole === 'doctor'">
          您今天有 <strong>{{ stats.pending }}</strong> 个待接诊咨询，<strong>{{ stats.chatting }}</strong> 个对话中
        </div>
        <div v-else-if="currentUserRole === 'resident'">
          您可以向今日值班医生发起在线咨询
        </div>
      </template>
    </el-alert>

    <!-- 统计卡片 -->
    <el-row :gutter="20" style="margin-bottom: 20px;">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="总咨询数" :value="stats.total">
            <template #prefix>
              <el-icon color="#409EFF"><ChatDotRound /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="待接诊" :value="stats.pending">
            <template #prefix>
              <el-icon color="#E6A23C"><Clock /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="对话中" :value="stats.chatting">
            <template #prefix>
              <el-icon color="#409EFF"><Message /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="已结束" :value="stats.answered">
            <template #prefix>
              <el-icon color="#67C23A"><Check /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>
    </el-row>

    <!-- 今日值班医生 -->
    <el-card style="margin-bottom: 20px;">
      <template #header>
        <div style="display: flex; align-items: center; justify-content: space-between;">
          <div>
            <el-icon color="#67C23A" style="margin-right: 5px;"><UserFilled /></el-icon>
            <span style="font-weight: bold;">今日值班医生</span>
          </div>
          <el-button size="small" type="primary" @click="showScheduleDialog" v-if="currentUserRole === 'admin'">
            排班管理
          </el-button>
        </div>
      </template>
      <div class="doctor-list">
        <el-card
          v-for="doctor in onlineDoctors"
          :key="doctor.user_id"
          shadow="hover"
          class="doctor-card"
        >
          <div class="doctor-info">
            <el-avatar :size="50" style="background-color: #409EFF;">
              {{ doctor.name.substring(0, 1) }}
            </el-avatar>
            <div class="doctor-details">
              <h3>{{ doctor.name }}</h3>
              <p>{{ doctor.department }} · {{ doctor.title }}</p>
              <div class="shifts">
                <el-tag
                  v-for="(shift, idx) in doctor.shifts"
                  :key="idx"
                  size="small"
                  type="success"
                  style="margin-right: 5px;"
                >
                  {{ getShiftLabel(shift.shift) }} ({{ shift.available }}人)
                </el-tag>
              </div>
            </div>
            <el-badge is-dot type="success" class="online-badge">在线</el-badge>
          </div>
        </el-card>
        <el-empty v-if="onlineDoctors.length === 0" description="暂无值班医生" />
      </div>
    </el-card>

    <!-- 操作栏 -->
    <div style="margin-bottom: 20px; display: flex; gap: 10px;">
      <el-button type="primary" @click="showNewConsultation" icon="Plus" v-if="currentUserRole !== 'doctor'">发起咨询</el-button>
      <el-select v-model="filterStatus" placeholder="状态筛选" style="width: 150px;" @change="loadData">
        <el-option label="全部" value="" />
        <el-option label="待接诊" value="pending" />
        <el-option label="对话中" value="chatting" />
        <el-option label="已结束" value="answered" />
      </el-select>
    </div>

    <!-- 咨询列表 -->
    <el-table :data="tableData" border>
      <el-table-column prop="consultation_id" label="ID" width="80" />
      <el-table-column prop="resident_name" label="居民" width="120" />
      <el-table-column prop="doctor_name" label="医生" width="120" />
      <el-table-column prop="question" label="咨询问题" show-overflow-tooltip min-width="200" />
      <el-table-column label="状态" width="100">
        <template #default="scope">
          <el-tag :type="getStatusType(scope.row.status)">
            {{ getStatusLabel(scope.row.status) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="咨询时间" width="170" />
      <el-table-column label="操作" width="150" fixed="right">
        <template #default="scope">
          <el-button size="small" type="primary" @click="openChat(scope.row)" icon="ChatDotRound">
            进入对话
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页 -->
    <el-pagination
      style="margin-top: 20px; justify-content: center;"
      @current-change="handlePageChange"
      :current-page="currentPage"
      :page-size="pageSize"
      layout="total, prev, pager, next"
      :total="total"
    />

    <!-- 发起咨询对话框 -->
    <el-dialog v-model="newConsultationVisible" title="发起在线咨询" width="600px">
      <el-form :model="consultationForm" label-width="100px" :rules="consultationRules" ref="consultationFormRef">
        <el-form-item label="选择医生" prop="doctor_id">
          <el-select v-model="consultationForm.doctor_id" placeholder="请选择医生" style="width: 100%;">
            <el-option
              v-for="doctor in onlineDoctors"
              :key="doctor.user_id"
              :label="`${doctor.name} - ${doctor.department}`"
              :value="doctor.user_id"
            >
              <span style="float: left">{{ doctor.name }}</span>
              <span style="float: right; color: #8492a6; font-size: 13px;">
                {{ doctor.department }}
              </span>
            </el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="选择居民" prop="resident_id">
          <el-select
            v-model="consultationForm.resident_id"
            placeholder="请选择居民"
            filterable
            style="width: 100%;"
          >
            <el-option
              v-for="resident in residents"
              :key="resident.resident_id"
              :label="`${resident.name} - ${resident.phone}`"
              :value="resident.resident_id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="咨询问题" prop="question">
          <el-input
            v-model="consultationForm.question"
            type="textarea"
            :rows="5"
            placeholder="请详细描述您的健康问题..."
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="newConsultationVisible = false">取消</el-button>
        <el-button type="primary" @click="submitConsultation" :loading="submitting">提交咨询</el-button>
      </template>
    </el-dialog>

    <!-- 聊天对话框 -->
    <el-dialog
      v-model="chatDialogVisible"
      :title="`在线咨询 - ${currentConsultation.resident_name || ''}`"
      width="800px"
      top="5vh"
      :close-on-click-modal="false"
    >
      <div class="chat-container">
        <!-- 咨询信息头部 -->
        <el-card shadow="never" class="chat-header">
          <el-row :gutter="20">
            <el-col :span="12">
              <p><strong>居民：</strong>{{ currentConsultation.resident_name }}</p>
              <p><strong>医生：</strong>{{ currentConsultation.doctor_name }}</p>
            </el-col>
            <el-col :span="12">
              <p><strong>状态：</strong>
                <el-tag :type="getStatusType(currentConsultation.status)" size="small">
                  {{ getStatusLabel(currentConsultation.status) }}
                </el-tag>
              </p>
              <p><strong>开始时间：</strong>{{ currentConsultation.created_at }}</p>
            </el-col>
          </el-row>
          <div style="margin-top: 10px;" v-if="currentUserRole === 'doctor' && currentConsultation.status !== 'answered'">
            <el-button size="small" type="success" @click="endConsultation">结束咨询</el-button>
          </div>
        </el-card>

        <!-- 聊天消息区域 -->
        <div class="chat-messages" ref="messagesContainer">
          <div
            v-for="msg in chatMessages"
            :key="msg.message_id"
            :class="['message-item', msg.sender_type === 'doctor' ? 'message-right' : 'message-left']"
          >
            <div class="message-avatar">
              <el-avatar :size="40" :style="{ backgroundColor: msg.sender_type === 'doctor' ? '#409EFF' : '#67C23A' }">
                {{ msg.sender_name ? msg.sender_name.substring(0, 1) : '?' }}
              </el-avatar>
            </div>
            <div class="message-body">
              <div class="message-header">
                <span class="message-sender">{{ msg.sender_name }}</span>
                <span class="message-time">{{ msg.created_at }}</span>
              </div>
              <div class="message-content">
                {{ msg.message_content }}
              </div>
            </div>
          </div>
          <div v-if="chatMessages.length === 0" style="text-align: center; padding: 50px; color: #999;">
            暂无消息，开始对话吧~
          </div>
        </div>

        <!-- 输入区域 -->
        <div class="chat-input-area" v-if="currentConsultation.status !== 'answered'">
          <el-input
            v-model="newMessage"
            type="textarea"
            :rows="3"
            placeholder="输入消息内容，按Ctrl+Enter发送..."
            @keydown.ctrl.enter="sendMessage"
            maxlength="500"
            show-word-limit
          />
          <div style="margin-top: 10px; text-align: right;">
            <el-button @click="sendMessage" type="primary" :loading="sending" icon="Position">
              发送消息
            </el-button>
          </div>
        </div>
        <div v-else class="consultation-ended">
          <el-alert type="info" :closable="false">
            <template #title>
              <el-icon><CircleCheck /></el-icon>
              该咨询已结束
            </template>
          </el-alert>
        </div>
      </div>
    </el-dialog>

    <!-- 排班管理对话框 -->
    <el-dialog v-model="scheduleDialogVisible" title="医生排班管理" width="900px">
      <div style="margin-bottom: 15px;">
        <el-button type="primary" @click="showAddSchedule" icon="Plus">添加排班</el-button>
        <el-date-picker
          v-model="scheduleDate"
          type="date"
          placeholder="选择日期"
          style="margin-left: 10px;"
          @change="loadSchedules"
        />
      </div>
      <el-table :data="schedules" border>
        <el-table-column prop="doctor_name" label="医生" width="120" />
        <el-table-column prop="doctor_department" label="科室" width="100" />
        <el-table-column label="时段" width="100">
          <template #default="scope">
            {{ getShiftLabel(scope.row.shift) }}
          </template>
        </el-table-column>
        <el-table-column label="可接诊" width="100">
          <template #default="scope">
            {{ scope.row.current_consultations }}/{{ scope.row.max_consultations }}
          </template>
        </el-table-column>
        <el-table-column prop="notes" label="备注" show-overflow-tooltip />
        <el-table-column label="操作" width="150">
          <template #default="scope">
            <el-button size="small" @click="editSchedule(scope.row)">编辑</el-button>
            <el-button size="small" type="danger" @click="deleteSchedule(scope.row.schedule_id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>

    <!-- 添加/编辑排班对话框 -->
    <el-dialog v-model="addScheduleVisible" :title="isEditSchedule ? '编辑排班' : '添加排班'" width="500px">
      <el-form :model="scheduleForm" label-width="100px">
        <el-form-item label="选择医生">
          <el-select v-model="scheduleForm.doctor_id" placeholder="请选择" style="width: 100%;">
            <el-option
              v-for="doctor in allDoctors"
              :key="doctor.user_id"
              :label="`${doctor.name} - ${doctor.department}`"
              :value="doctor.user_id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="值班日期">
          <el-date-picker v-model="scheduleForm.schedule_date" type="date" style="width: 100%;" />
        </el-form-item>
        <el-form-item label="时段">
          <el-select v-model="scheduleForm.shift" placeholder="请选择" style="width: 100%;">
            <el-option label="上午 (08:00-12:00)" value="morning" />
            <el-option label="下午 (14:00-18:00)" value="afternoon" />
            <el-option label="晚上 (19:00-22:00)" value="evening" />
          </el-select>
        </el-form-item>
        <el-form-item label="最大接诊数">
          <el-input-number v-model="scheduleForm.max_consultations" :min="1" :max="50" style="width: 100%;" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="scheduleForm.notes" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="addScheduleVisible = false">取消</el-button>
        <el-button type="primary" @click="submitSchedule">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick, onUnmounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { consultationApi, residentApi, userApi } from '../api'

const tableData = ref([])
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
const filterStatus = ref('')
const newConsultationVisible = ref(false)
const chatDialogVisible = ref(false)
const scheduleDialogVisible = ref(false)
const addScheduleVisible = ref(false)
const onlineDoctors = ref([])
const residents = ref([])
const allDoctors = ref([])
const currentConsultation = ref({})
const chatMessages = ref([])
const newMessage = ref('')
const sending = ref(false)
const submitting = ref(false)
const messagesContainer = ref(null)
const currentUserRole = ref('')
const currentUserId = ref(null)
const consultationFormRef = ref(null)
const schedules = ref([])
const scheduleDate = ref(new Date())
const isEditSchedule = ref(false)
const editScheduleId = ref(null)

// 轮询定时器
let pollingTimer = null

const stats = ref({
  total: 0,
  pending: 0,
  chatting: 0,
  answered: 0
})

const consultationForm = ref({
  resident_id: null,
  doctor_id: null,
  question: ''
})

const scheduleForm = ref({
  doctor_id: null,
  schedule_date: new Date(),
  shift: '',
  max_consultations: 10,
  notes: ''
})

const consultationRules = {
  doctor_id: [{ required: true, message: '请选择医生', trigger: 'change' }],
  resident_id: [{ required: true, message: '请选择居民', trigger: 'change' }],
  question: [{ required: true, message: '请输入咨询问题', trigger: 'blur' }]
}

onMounted(async () => {
  const userStr = localStorage.getItem('user')
  if (userStr) {
    const user = JSON.parse(userStr)
    currentUserRole.value = user.role
    currentUserId.value = user.user_id
  }

  loadData()
  loadOnlineDoctors()
  loadStats()
  loadResidents()
  loadAllDoctors()
})

onUnmounted(() => {
  if (pollingTimer) {
    clearInterval(pollingTimer)
  }
})

const loadData = async () => {
  try {
    const params = {
      page: currentPage.value,
      per_page: pageSize.value,
      status: filterStatus.value
    }

    // 根据角色过滤数据
    if (currentUserRole.value === 'doctor') {
      params.doctor_id = currentUserId.value
    } else if (currentUserRole.value === 'resident') {
      params.resident_id = currentUserId.value
    }

    const res = await consultationApi.getList(params)
    tableData.value = res.data.data
    total.value = res.data.total
  } catch (error) {
    ElMessage.error('加载数据失败')
  }
}

const loadOnlineDoctors = async () => {
  try {
    const res = await consultationApi.getOnlineDoctors()
    onlineDoctors.value = res.data.data
  } catch (error) {
    console.error('加载医生列表失败', error)
  }
}

const loadAllDoctors = async () => {
  try {
    const res = await userApi.getDoctors()
    allDoctors.value = res.data.data
  } catch (error) {
    console.error('加载医生列表失败', error)
  }
}

const loadStats = async () => {
  try {
    const res = await consultationApi.getStats()
    stats.value = res.data.data
  } catch (error) {
    console.error('加载统计失败', error)
  }
}

const loadResidents = async () => {
  try {
    const res = await residentApi.getList({ per_page: 100 })
    residents.value = res.data.data
  } catch (error) {
    console.error('加载居民列表失败', error)
  }
}

const loadSchedules = async () => {
  try {
    const dateStr = scheduleDate.value.toISOString().split('T')[0]
    const res = await consultationApi.getSchedules({ date: dateStr })
    schedules.value = res.data.data
  } catch (error) {
    ElMessage.error('加载排班失败')
  }
}

const showNewConsultation = () => {
  consultationForm.value = {
    resident_id: null,
    doctor_id: null,
    question: ''
  }
  newConsultationVisible.value = true
}

const submitConsultation = async () => {
  if (!consultationFormRef.value) return

  await consultationFormRef.value.validate(async (valid) => {
    if (!valid) return

    submitting.value = true
    try {
      await consultationApi.create(consultationForm.value)
      ElMessage.success('咨询提交成功')
      newConsultationVisible.value = false
      loadData()
      loadStats()
    } catch (error) {
      ElMessage.error('提交失败')
    } finally {
      submitting.value = false
    }
  })
}

const openChat = async (row) => {
  currentConsultation.value = row
  chatDialogVisible.value = true
  newMessage.value = ''
  await loadChatMessages()

  // 开始轮询新消息
  startPolling()
}

const loadChatMessages = async () => {
  try {
    const res = await consultationApi.getMessages(currentConsultation.value.consultation_id)
    chatMessages.value = res.data.data
    await nextTick()
    scrollToBottom()
  } catch (error) {
    ElMessage.error('加载消息失败')
  }
}

const sendMessage = async () => {
  if (!newMessage.value.trim()) {
    ElMessage.warning('请输入消息内容')
    return
  }

  sending.value = true
  try {
    await consultationApi.sendMessage(currentConsultation.value.consultation_id, {
      sender_id: currentUserId.value,
      sender_type: currentUserRole.value === 'doctor' ? 'doctor' : 'resident',
      message_content: newMessage.value
    })

    newMessage.value = ''
    await loadChatMessages()
    loadData()
  } catch (error) {
    ElMessage.error('发送失败')
  } finally {
    sending.value = false
  }
}

const endConsultation = async () => {
  try {
    await ElMessageBox.confirm('确定要结束本次咨询吗？', '提示', {
      type: 'warning'
    })

    await consultationApi.updateStatus(currentConsultation.value.consultation_id, {
      status: 'answered'
    })

    ElMessage.success('咨询已结束')
    chatDialogVisible.value = false
    loadData()
    loadStats()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

const startPolling = () => {
  // 清除之前的定时器
  if (pollingTimer) {
    clearInterval(pollingTimer)
  }

  // 每3秒检查一次新消息
  pollingTimer = setInterval(async () => {
    if (chatDialogVisible.value) {
      const oldLength = chatMessages.value.length
      await loadChatMessages()
      // 如果有新消息，播放提示音（可选）
      if (chatMessages.value.length > oldLength) {
        // 可以添加声音提示
      }
    } else {
      clearInterval(pollingTimer)
    }
  }, 3000)
}

const scrollToBottom = () => {
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
}

const showScheduleDialog = () => {
  scheduleDialogVisible.value = true
  loadSchedules()
}

const showAddSchedule = () => {
  isEditSchedule.value = false
  scheduleForm.value = {
    doctor_id: null,
    schedule_date: scheduleDate.value,
    shift: '',
    max_consultations: 10,
    notes: ''
  }
  addScheduleVisible.value = true
}

const editSchedule = (row) => {
  isEditSchedule.value = true
  editScheduleId.value = row.schedule_id
  scheduleForm.value = {
    doctor_id: row.doctor_id,
    schedule_date: new Date(row.schedule_date),
    shift: row.shift,
    max_consultations: row.max_consultations,
    notes: row.notes
  }
  addScheduleVisible.value = true
}

const submitSchedule = async () => {
  const data = {
    ...scheduleForm.value,
    schedule_date: scheduleForm.value.schedule_date.toISOString().split('T')[0]
  }

  try {
    if (isEditSchedule.value) {
      await consultationApi.updateSchedule(editScheduleId.value, data)
      ElMessage.success('更新成功')
    } else {
      await consultationApi.createSchedule(data)
      ElMessage.success('添加成功')
    }
    addScheduleVisible.value = false
    loadSchedules()
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

const deleteSchedule = async (id) => {
  try {
    await ElMessageBox.confirm('确定删除该排班吗？', '提示', { type: 'warning' })
    await consultationApi.deleteSchedule(id)
    ElMessage.success('删除成功')
    loadSchedules()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

const getStatusType = (status) => {
  const map = {
    'pending': 'warning',
    'chatting': 'primary',
    'answered': 'success',
    'cancelled': 'info'
  }
  return map[status] || 'info'
}

const getStatusLabel = (status) => {
  const map = {
    'pending': '待接诊',
    'chatting': '对话中',
    'answered': '已结束',
    'cancelled': '已取消'
  }
  return map[status] || status
}

const getShiftLabel = (shift) => {
  const map = {
    'morning': '上午',
    'afternoon': '下午',
    'evening': '晚上'
  }
  return map[shift] || shift
}

const welcomeMessage = computed(() => {
  if (currentUserRole.value === 'doctor') {
    return `欢迎您，${currentUserId.value}号医生！`
  } else if (currentUserRole.value === 'resident') {
    return '在线咨询服务'
  }
  return '医生线上坐诊管理'
})

const handlePageChange = (page) => {
  currentPage.value = page
  loadData()
}
</script>

<style scoped>
.consultations-page {
  padding: 20px;
}

.stat-card {
  cursor: pointer;
  transition: transform 0.2s;
}

.stat-card:hover {
  transform: translateY(-5px);
}

.doctor-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 15px;
}

.doctor-card {
  position: relative;
}

.doctor-info {
  display: flex;
  align-items: center;
  gap: 15px;
}

.doctor-details h3 {
  margin: 0 0 5px 0;
  font-size: 16px;
}

.doctor-details p {
  margin: 0;
  color: #666;
  font-size: 13px;
}

.shifts {
  margin-top: 8px;
}

.online-badge {
  position: absolute;
  top: 10px;
  right: 10px;
}

.chat-container {
  display: flex;
  flex-direction: column;
  height: 600px;
}

.chat-header {
  margin-bottom: 15px;
  background: #f5f7fa;
}

.chat-header p {
  margin: 5px 0;
  font-size: 14px;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  background: #f5f7fa;
  border-radius: 4px;
  margin-bottom: 15px;
}

.message-item {
  display: flex;
  margin-bottom: 20px;
  animation: fadeIn 0.3s ease-in;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.message-left {
  justify-content: flex-start;
}

.message-right {
  justify-content: flex-end;
  flex-direction: row-reverse;
}

.message-avatar {
  flex-shrink: 0;
}

.message-body {
  max-width: 60%;
  margin: 0 10px;
}

.message-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 5px;
  font-size: 12px;
  color: #999;
}

.message-sender {
  font-weight: bold;
  color: #666;
}

.message-time {
  font-size: 11px;
}

.message-content {
  padding: 12px 15px;
  border-radius: 8px;
  line-height: 1.6;
  word-break: break-word;
  white-space: pre-wrap;
}

.message-left .message-content {
  background: #fff;
  border: 1px solid #e4e7ed;
}

.message-right .message-content {
  background: #409eff;
  color: white;
}

.chat-input-area {
  border-top: 1px solid #e4e7ed;
  padding-top: 15px;
}

.consultation-ended {
  text-align: center;
  padding: 20px;
}
</style>
