<template>
  <div class="appointments-page">
    <h2>医生预约与随访记录</h2>

    <!-- 个性化欢迎信息 -->
    <el-alert
      :title="welcomeMessage"
      :type="currentUserRole === 'doctor' ? 'success' : 'info'"
      :closable="false"
      style="margin-bottom: 20px;"
    >
      <template #default>
        <div v-if="currentUserRole === 'doctor'">
          您今天有 <strong>{{ todayAppointments }}</strong> 个预约，其中 <strong>{{ pendingAppointments }}</strong> 个待处理
        </div>
        <div v-else-if="currentUserRole === 'resident'">
          这里显示您的预约记录和随访提醒
        </div>
      </template>
    </el-alert>

    <!-- 操作栏 -->
    <div style="margin-bottom: 20px; display: flex; gap: 10px; flex-wrap: wrap; align-items: center;">
      <el-button type="primary" @click="showAddDialog" icon="Plus" v-if="canCreateAppointment">
        新增预约
      </el-button>
      <el-button type="success" @click="showFollowUpDialog" icon="Calendar" v-if="currentUserRole === 'doctor'">
        添加随访
      </el-button>
      <el-select v-model="filterStatus" placeholder="按状态筛选" style="width: 150px;" clearable @change="handleFilter">
        <el-option label="全部" :value="null" />
        <el-option label="待确认" value="pending" />
        <el-option label="已确认" value="confirmed" />
        <el-option label="已完成" value="completed" />
        <el-option label="已取消" value="cancelled" />
      </el-select>
      <el-date-picker
        v-model="dateRange"
        type="daterange"
        range-separator="至"
        start-placeholder="开始日期"
        end-placeholder="结束日期"
        style="width: 240px;"
        @change="handleFilter"
      />
    </div>

    <!-- 统计卡片 (医生视角) -->
    <el-row :gutter="20" style="margin-bottom: 20px;" v-if="currentUserRole === 'doctor'">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="今日预约" :value="todayAppointments">
            <template #prefix>
              <el-icon color="#409EFF"><Calendar /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="待处理" :value="pendingAppointments">
            <template #prefix>
              <el-icon color="#E6A23C"><Clock /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="本周预约" :value="weekAppointments">
            <template #prefix>
              <el-icon color="#67C23A"><DocumentChecked /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="待随访" :value="followUpCount">
            <template #prefix>
              <el-icon color="#F56C6C"><Bell /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>
    </el-row>

    <!-- 预约列表 -->
    <el-table :data="tableData" border>
      <el-table-column prop="appointment_id" label="ID" width="80" />
      <el-table-column prop="resident_name" label="居民姓名" width="120" />
      <el-table-column prop="doctor_name" label="医生姓名" width="120" v-if="currentUserRole !== 'doctor'" />
      <el-table-column prop="appointment_date" label="预约时间" width="170" />
      <el-table-column prop="reason" label="预约原因" show-overflow-tooltip min-width="200" />
      <el-table-column label="状态" width="100">
        <template #default="scope">
          <el-tag :type="getStatusType(scope.row.status)">
            {{ getStatusText(scope.row.status) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="notes" label="备注" show-overflow-tooltip v-if="currentUserRole === 'doctor'" />
      <el-table-column label="操作" width="280" fixed="right">
        <template #default="scope">
          <el-button size="small" @click="showDetailDialog(scope.row)" icon="View">详情</el-button>
          <el-button size="small" @click="showEditDialog(scope.row)" v-if="canEdit(scope.row)" icon="Edit">编辑</el-button>
          <el-button
            size="small"
            type="success"
            @click="handleConfirm(scope.row.appointment_id)"
            v-if="currentUserRole === 'doctor' && scope.row.status === 'pending'"
          >
            确认
          </el-button>
          <el-button
            size="small"
            type="primary"
            @click="handleComplete(scope.row.appointment_id)"
            v-if="currentUserRole === 'doctor' && scope.row.status === 'confirmed'"
          >
            完成
          </el-button>
          <el-button
            size="small"
            type="danger"
            @click="handleDelete(scope.row.appointment_id)"
            v-if="canDelete(scope.row)"
          >
            取消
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

    <!-- 新增/编辑预约对话框 -->
    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑预约' : '新增预约'" width="600px">
      <el-form :model="form" label-width="100px" :rules="formRules" ref="formRef">
        <el-form-item label="选择居民" prop="resident_id">
          <el-select
            v-model="form.resident_id"
            placeholder="请选择居民"
            filterable
            style="width: 100%;"
            :disabled="currentUserRole === 'resident'"
          >
            <el-option
              v-for="resident in residents"
              :key="resident.resident_id"
              :label="`${resident.name} - ${resident.phone}`"
              :value="resident.resident_id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="选择医生" prop="doctor_id">
          <el-select v-model="form.doctor_id" placeholder="请选择医生" style="width: 100%;">
            <el-option
              v-for="doctor in doctors"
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
        <el-form-item label="预约时间" prop="appointment_date">
          <el-date-picker
            v-model="form.appointment_date"
            type="datetime"
            placeholder="选择日期时间"
            style="width: 100%;"
            :disabled-date="disabledDate"
          />
        </el-form-item>
        <el-form-item label="预约原因" prop="reason">
          <el-input
            v-model="form.reason"
            type="textarea"
            :rows="3"
            placeholder="请详细描述预约原因..."
          />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.notes" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">确定</el-button>
      </template>
    </el-dialog>

    <!-- 预约详情对话框 -->
    <el-dialog v-model="detailVisible" title="预约详情" width="600px">
      <el-descriptions :column="2" border v-if="currentDetail">
        <el-descriptions-item label="预约ID">{{ currentDetail.appointment_id }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusType(currentDetail.status)">
            {{ getStatusText(currentDetail.status) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="居民姓名">{{ currentDetail.resident_name }}</el-descriptions-item>
        <el-descriptions-item label="医生姓名">{{ currentDetail.doctor_name }}</el-descriptions-item>
        <el-descriptions-item label="预约时间" :span="2">{{ currentDetail.appointment_date }}</el-descriptions-item>
        <el-descriptions-item label="预约原因" :span="2">{{ currentDetail.reason || '无' }}</el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">{{ currentDetail.notes || '无' }}</el-descriptions-item>
        <el-descriptions-item label="创建时间" :span="2">{{ currentDetail.created_at }}</el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
      </template>
    </el-dialog>

    <!-- 添加随访对话框 -->
    <el-dialog v-model="followUpVisible" title="添加随访记录" width="600px">
      <el-form :model="followUpForm" label-width="100px">
        <el-form-item label="选择居民">
          <el-select v-model="followUpForm.resident_id" placeholder="请选择" filterable style="width: 100%;">
            <el-option
              v-for="resident in residents"
              :key="resident.resident_id"
              :label="`${resident.name} - ${resident.phone}`"
              :value="resident.resident_id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="随访时间">
          <el-date-picker
            v-model="followUpForm.appointment_date"
            type="datetime"
            style="width: 100%;"
          />
        </el-form-item>
        <el-form-item label="随访原因">
          <el-input v-model="followUpForm.reason" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="followUpForm.notes" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="followUpVisible = false">取消</el-button>
        <el-button type="primary" @click="handleFollowUpSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { appointmentApi, residentApi, userApi } from '../api'

const tableData = ref([])
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
const dialogVisible = ref(false)
const detailVisible = ref(false)
const followUpVisible = ref(false)
const isEdit = ref(false)
const editId = ref(null)
const filterStatus = ref(null)
const dateRange = ref(null)
const currentDetail = ref(null)
const submitting = ref(false)
const formRef = ref(null)

const residents = ref([])
const doctors = ref([])
const currentUserRole = ref('')
const currentUserId = ref(null)
const currentUserName = ref('')

// 统计数据
const todayAppointments = ref(0)
const pendingAppointments = ref(0)
const weekAppointments = ref(0)
const followUpCount = ref(0)

const form = ref({
  resident_id: null,
  doctor_id: null,
  appointment_date: '',
  reason: '',
  notes: ''
})

const followUpForm = ref({
  resident_id: null,
  appointment_date: '',
  reason: '',
  notes: ''
})

const formRules = {
  resident_id: [{ required: true, message: '请选择居民', trigger: 'change' }],
  doctor_id: [{ required: true, message: '请选择医生', trigger: 'change' }],
  appointment_date: [{ required: true, message: '请选择预约时间', trigger: 'change' }],
  reason: [{ required: true, message: '请输入预约原因', trigger: 'blur' }]
}

const welcomeMessage = computed(() => {
  if (currentUserRole.value === 'doctor') {
    return `欢迎您，${currentUserName.value}医生！`
  } else if (currentUserRole.value === 'resident') {
    return `您好，${currentUserName.value}！`
  }
  return '医生预约与随访管理'
})

const canCreateAppointment = computed(() => {
  return ['admin', 'nurse', 'resident'].includes(currentUserRole.value)
})

const canEdit = (row) => {
  if (currentUserRole.value === 'admin' || currentUserRole.value === 'nurse') {
    return true
  }
  if (currentUserRole.value === 'resident' && row.status === 'pending') {
    return true
  }
  if (currentUserRole.value === 'doctor') {
    return true
  }
  return false
}

const canDelete = (row) => {
  if (currentUserRole.value === 'admin') return true
  if (currentUserRole.value === 'resident' && row.status === 'pending') return true
  if (currentUserRole.value === 'doctor') return true
  return false
}

const disabledDate = (time) => {
  return time.getTime() < Date.now() - 8.64e7 // 不能选择过去的日期
}

onMounted(async () => {
  const userStr = localStorage.getItem('user')
  if (userStr) {
    const user = JSON.parse(userStr)
    currentUserRole.value = user.role
    currentUserId.value = user.user_id
    currentUserName.value = user.name
  }

  loadData()
  loadResidents()
  loadDoctors()

  if (currentUserRole.value === 'doctor') {
    loadStatistics()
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

    const res = await appointmentApi.getList(params)
    tableData.value = res.data.data
    total.value = res.data.total
  } catch (error) {
    ElMessage.error('加载数据失败')
  }
}

const loadResidents = async () => {
  try {
    const res = await residentApi.getList({ per_page: 100 })
    residents.value = res.data.data

    // 如果是居民登录，预设自己的ID
    if (currentUserRole.value === 'resident') {
      // 这里需要根据user_id找到对应的resident_id
      // 简化处理：假设居民可以看到自己
      form.value.resident_id = residents.value[0]?.resident_id
    }
  } catch (error) {
    console.error('加载居民列表失败', error)
  }
}

const loadDoctors = async () => {
  try {
    const res = await userApi.getDoctors()
    doctors.value = res.data.data
  } catch (error) {
    console.error('加载医生列表失败', error)
  }
}

const loadStatistics = async () => {
  try {
    const today = new Date().toISOString().split('T')[0]
    const allRes = await appointmentApi.getList({
      doctor_id: currentUserId.value,
      per_page: 1000
    })

    const allAppointments = allRes.data.data

    // 统计今日预约
    todayAppointments.value = allAppointments.filter(a =>
      a.appointment_date.startsWith(today)
    ).length

    // 待处理预约
    pendingAppointments.value = allAppointments.filter(a =>
      a.status === 'pending'
    ).length

    // 本周预约 (简化计算)
    const weekStart = new Date()
    weekStart.setDate(weekStart.getDate() - weekStart.getDay())
    weekAppointments.value = allAppointments.filter(a => {
      const aptDate = new Date(a.appointment_date)
      return aptDate >= weekStart
    }).length

    // 待随访数量 (已完成但需要随访的)
    followUpCount.value = allAppointments.filter(a =>
      a.status === 'completed' && a.reason && a.reason.includes('随访')
    ).length

  } catch (error) {
    console.error('加载统计数据失败', error)
  }
}

const handleFilter = () => {
  currentPage.value = 1
  loadData()
}

const showAddDialog = () => {
  isEdit.value = false
  form.value = {
    resident_id: currentUserRole.value === 'resident' ? residents.value[0]?.resident_id : null,
    doctor_id: null,
    appointment_date: '',
    reason: '',
    notes: ''
  }
  dialogVisible.value = true
}

const showEditDialog = (row) => {
  isEdit.value = true
  editId.value = row.appointment_id
  form.value = {
    resident_id: row.resident_id,
    doctor_id: row.doctor_id,
    appointment_date: row.appointment_date,
    reason: row.reason,
    notes: row.notes
  }
  dialogVisible.value = true
}

const showDetailDialog = (row) => {
  currentDetail.value = row
  detailVisible.value = true
}

const showFollowUpDialog = () => {
  followUpForm.value = {
    resident_id: null,
    appointment_date: '',
    reason: '随访检查',
    notes: ''
  }
  followUpVisible.value = true
}

const handleSubmit = async () => {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (!valid) return

    submitting.value = true
    try {
      const data = {
        ...form.value,
        appointment_date: new Date(form.value.appointment_date).toISOString()
      }

      if (isEdit.value) {
        await appointmentApi.update(editId.value, data)
        ElMessage.success('更新成功')
      } else {
        await appointmentApi.create(data)
        ElMessage.success('预约成功')
      }

      dialogVisible.value = false
      loadData()
      if (currentUserRole.value === 'doctor') {
        loadStatistics()
      }
    } catch (error) {
      ElMessage.error(isEdit.value ? '更新失败' : '预约失败')
    } finally {
      submitting.value = false
    }
  })
}

const handleFollowUpSubmit = async () => {
  try {
    const data = {
      ...followUpForm.value,
      doctor_id: currentUserId.value,
      appointment_date: new Date(followUpForm.value.appointment_date).toISOString()
    }

    await appointmentApi.create(data)
    ElMessage.success('随访记录添加成功')
    followUpVisible.value = false
    loadData()
    loadStatistics()
  } catch (error) {
    ElMessage.error('添加失败')
  }
}

const handleConfirm = async (id) => {
  try {
    await appointmentApi.update(id, { status: 'confirmed' })
    ElMessage.success('预约已确认')
    loadData()
    loadStatistics()
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

const handleComplete = async (id) => {
  try {
    await appointmentApi.update(id, { status: 'completed' })
    ElMessage.success('标记为已完成')
    loadData()
    loadStatistics()
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

const handleDelete = async (id) => {
  try {
    await ElMessageBox.confirm('确定取消该预约吗？', '提示', { type: 'warning' })
    await appointmentApi.delete(id)
    ElMessage.success('预约已取消')
    loadData()
    if (currentUserRole.value === 'doctor') {
      loadStatistics()
    }
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

const handlePageChange = (page) => {
  currentPage.value = page
  loadData()
}

const getStatusType = (status) => {
  const map = {
    pending: 'warning',
    confirmed: 'primary',
    completed: 'success',
    cancelled: 'info'
  }
  return map[status] || 'info'
}

const getStatusText = (status) => {
  const map = {
    pending: '待确认',
    confirmed: '已确认',
    completed: '已完成',
    cancelled: '已取消'
  }
  return map[status] || status
}
</script>

<style scoped>
.appointments-page {
  padding: 20px;
}

.stat-card {
  cursor: pointer;
  transition: transform 0.2s;
}

.stat-card:hover {
  transform: translateY(-5px);
}
</style>
