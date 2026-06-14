<template>
  <div class="residents-container">
    <!-- 页面标题 -->
    <div class="page-header">
      <div class="header-content">
        <h1 class="page-title">居民健康档案管理</h1>
        <p class="page-subtitle">管理社区居民基本信息与健康档案</p>
      </div>
    </div>

    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <div class="stat-card stat-card-primary">
          <div class="stat-icon-wrapper">
            <el-icon class="stat-icon"><User /></el-icon>
          </div>
          <div class="stat-content">
            <p class="stat-label">总居民数</p>
            <h3 class="stat-value">{{ total }}</h3>
          </div>
          <div class="stat-decoration"></div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card stat-card-success">
          <div class="stat-icon-wrapper">
            <el-icon class="stat-icon"><CircleCheck /></el-icon>
          </div>
          <div class="stat-content">
            <p class="stat-label">健康居民</p>
            <h3 class="stat-value">{{ Math.floor(total * 0.85) }}</h3>
          </div>
          <div class="stat-decoration"></div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card stat-card-warning">
          <div class="stat-icon-wrapper">
            <el-icon class="stat-icon"><Warning /></el-icon>
          </div>
          <div class="stat-content">
            <p class="stat-label">需关注</p>
            <h3 class="stat-value">{{ Math.floor(total * 0.12) }}</h3>
          </div>
          <div class="stat-decoration"></div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card stat-card-info">
          <div class="stat-icon-wrapper">
            <el-icon class="stat-icon"><DocumentAdd /></el-icon>
          </div>
          <div class="stat-content">
            <p class="stat-label">本月新增</p>
            <h3 class="stat-value">{{ Math.floor(total * 0.03) }}</h3>
          </div>
          <div class="stat-decoration"></div>
        </div>
      </el-col>
    </el-row>

    <!-- 操作栏 -->
    <el-card class="operation-card" shadow="never">
      <div class="operation-bar">
        <div class="operation-buttons">
          <el-button type="primary" @click="showAddDialog" size="large">
            <el-icon><Plus /></el-icon>
            <span>添加居民</span>
          </el-button>
          <el-button type="success" @click="handleExport" size="large">
            <el-icon><Download /></el-icon>
            <span>导出CSV</span>
          </el-button>
          <el-button type="warning" @click="showImportDialog" size="large">
            <el-icon><Upload /></el-icon>
            <span>导入CSV</span>
          </el-button>
        </div>
        <div class="search-wrapper">
          <el-input
            v-model="searchQuery"
            placeholder="搜索姓名/身份证/电话"
            size="large"
            clearable
            @clear="handleSearch"
            @keyup.enter="handleSearch"
            class="search-input"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
            <template #append>
              <el-button @click="handleSearch" :icon="Search">搜索</el-button>
            </template>
          </el-input>
        </div>
      </div>
    </el-card>

    <!-- 数据表格 -->
    <el-card class="table-card" shadow="never">
      <el-table :data="tableData" class="residents-table" stripe>
        <el-table-column prop="resident_id" label="ID" width="80" align="center" />
        <el-table-column prop="name" label="姓名" width="120">
          <template #default="scope">
            <div class="name-cell">
              <el-avatar :size="36" class="avatar">
                {{ scope.row.name.charAt(0) }}
              </el-avatar>
              <span class="name-text">{{ scope.row.name }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="gender" label="性别" width="80" align="center">
          <template #default="scope">
            <el-tag :type="scope.row.gender === '男' ? 'primary' : 'danger'" size="small" round>
              {{ scope.row.gender }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="age" label="年龄" width="80" align="center">
          <template #default="scope">
            <span class="age-text">{{ scope.row.age }}岁</span>
          </template>
        </el-table-column>
        <el-table-column prop="phone" label="联系电话" width="140" />
        <el-table-column prop="address" label="家庭地址" show-overflow-tooltip min-width="180" />
        <el-table-column label="健康状态" width="100" align="center">
          <template #default="scope">
            <el-tag :type="getHealthStatusType(scope.row)" size="small" round effect="plain">
              <el-icon style="margin-right: 4px;"><CircleCheck /></el-icon>
              {{ getHealthStatus(scope.row) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="340" fixed="right" align="center">
          <template #default="scope">
            <div class="action-buttons">
              <el-button size="small" type="primary" @click="viewDetail(scope.row)" link>
                <el-icon><View /></el-icon>
                <span>详情</span>
              </el-button>
              <el-button size="small" type="success" @click="viewHistory(scope.row)" link>
                <el-icon><Document /></el-icon>
                <span>病史</span>
              </el-button>
              <el-button size="small" type="warning" @click="showEditDialog(scope.row)" link>
                <el-icon><Edit /></el-icon>
                <span>编辑</span>
              </el-button>
              <el-button size="small" type="danger" @click="handleDelete(scope.row.resident_id)" link>
                <el-icon><Delete /></el-icon>
                <span>删除</span>
              </el-button>
            </div>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-wrapper">
        <el-pagination
          @current-change="handlePageChange"
          :current-page="currentPage"
          :page-size="pageSize"
          layout="total, prev, pager, next, jumper"
          :total="total"
          background
        />
      </div>
    </el-card>

    <!-- 添加/编辑居民对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑居民信息' : '添加居民档案'"
      width="650px"
      class="resident-dialog"
      :close-on-click-modal="false"
    >
      <el-form :model="form" label-width="120px" :rules="formRules" ref="formRef" class="resident-form">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="姓名" prop="name">
              <el-input v-model="form.name" placeholder="请输入姓名" size="large">
                <template #prefix>
                  <el-icon><User /></el-icon>
                </template>
              </el-input>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="性别" prop="gender">
              <el-radio-group v-model="form.gender" size="large">
                <el-radio-button label="男">男</el-radio-button>
                <el-radio-button label="女">女</el-radio-button>
              </el-radio-group>
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="年龄" prop="age">
              <el-input-number v-model="form.age" :min="0" :max="150" style="width: 100%;" size="large" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="出生日期">
              <el-date-picker
                v-model="form.birth_date"
                type="date"
                placeholder="选择日期"
                style="width: 100%;"
                size="large"
              />
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="身份证号" prop="id_card">
          <el-input v-model="form.id_card" placeholder="18位身份证号" maxlength="18" size="large">
            <template #prefix>
              <el-icon><Postcard /></el-icon>
            </template>
          </el-input>
        </el-form-item>

        <el-form-item label="联系电话" prop="phone">
          <el-input v-model="form.phone" placeholder="手机号码" maxlength="11" size="large">
            <template #prefix>
              <el-icon><Phone /></el-icon>
            </template>
          </el-input>
        </el-form-item>

        <el-form-item label="家庭地址">
          <el-input v-model="form.address" type="textarea" :rows="2" placeholder="详细地址" size="large" />
        </el-form-item>

        <el-divider content-position="left">
          <el-icon><User /></el-icon>
          <span style="margin-left: 8px;">紧急联系人信息</span>
        </el-divider>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="紧急联系人">
              <el-input v-model="form.emergency_contact" placeholder="联系人姓名" size="large">
                <template #prefix>
                  <el-icon><User /></el-icon>
                </template>
              </el-input>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="联系电话">
              <el-input v-model="form.emergency_phone" placeholder="联系人电话" maxlength="11" size="large">
                <template #prefix>
                  <el-icon><Phone /></el-icon>
                </template>
              </el-input>
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="dialogVisible = false" size="large">取消</el-button>
          <el-button type="primary" @click="handleSubmit" size="large">
            <el-icon><Check /></el-icon>
            <span>确定</span>
          </el-button>
        </div>
      </template>
    </el-dialog>

    <!-- 居民详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="居民健康档案详情"
      width="900px"
      top="5vh"
      class="detail-dialog"
    >
      <el-tabs v-model="activeTab" class="detail-tabs">
        <!-- 基本信息 -->
        <el-tab-pane name="basic">
          <template #label>
            <span class="tab-label">
              <el-icon><User /></el-icon>
              <span>基本信息</span>
            </span>
          </template>
          <el-descriptions :column="2" border class="detail-descriptions">
            <el-descriptions-item label="姓名" label-class-name="desc-label">
              <span class="desc-value">{{ currentResident.name }}</span>
            </el-descriptions-item>
            <el-descriptions-item label="性别" label-class-name="desc-label">
              <el-tag :type="currentResident.gender === '男' ? 'primary' : 'danger'" size="small" round>
                {{ currentResident.gender }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="年龄" label-class-name="desc-label">
              <span class="desc-value">{{ currentResident.age }}岁</span>
            </el-descriptions-item>
            <el-descriptions-item label="身份证号" label-class-name="desc-label">
              <span class="desc-value">{{ currentResident.id_card }}</span>
            </el-descriptions-item>
            <el-descriptions-item label="联系电话" label-class-name="desc-label">
              <span class="desc-value">{{ currentResident.phone }}</span>
            </el-descriptions-item>
            <el-descriptions-item label="家庭地址" :span="2" label-class-name="desc-label">
              <span class="desc-value">{{ currentResident.address }}</span>
            </el-descriptions-item>
            <el-descriptions-item label="紧急联系人" label-class-name="desc-label">
              <span class="desc-value">{{ currentResident.emergency_contact }}</span>
            </el-descriptions-item>
            <el-descriptions-item label="紧急联系电话" label-class-name="desc-label">
              <span class="desc-value">{{ currentResident.emergency_phone }}</span>
            </el-descriptions-item>
            <el-descriptions-item label="建档时间" :span="2" label-class-name="desc-label">
              <span class="desc-value">{{ currentResident.created_at }}</span>
            </el-descriptions-item>
          </el-descriptions>
        </el-tab-pane>

        <!-- 健康数据 -->
        <el-tab-pane name="health">
          <template #label>
            <span class="tab-label">
              <el-icon><DataLine /></el-icon>
              <span>健康数据</span>
            </span>
          </template>
          <div v-if="healthRecords.length > 0">
            <el-table :data="healthRecords" stripe max-height="400" class="health-records-table">
              <el-table-column prop="check_date" label="检测日期" width="180" />
              <el-table-column label="血压" width="120" align="center">
                <template #default="scope">
                  <span class="health-value">{{ scope.row.blood_pressure_systolic }}/{{ scope.row.blood_pressure_diastolic }}</span>
                </template>
              </el-table-column>
              <el-table-column label="血糖" width="100" align="center">
                <template #default="scope">
                  <span class="health-value">{{ scope.row.blood_sugar }}</span>
                </template>
              </el-table-column>
              <el-table-column label="体温" width="100" align="center">
                <template #default="scope">
                  <span class="health-value">{{ scope.row.temperature }}°C</span>
                </template>
              </el-table-column>
              <el-table-column label="心率" width="100" align="center">
                <template #default="scope">
                  <span class="health-value">{{ scope.row.heart_rate }}次/分</span>
                </template>
              </el-table-column>
              <el-table-column prop="notes" label="备注" show-overflow-tooltip />
            </el-table>
          </div>
          <el-empty v-else description="暂无健康检测记录" :image-size="120" />
        </el-tab-pane>

        <!-- 病史记录 -->
        <el-tab-pane name="medical">
          <template #label>
            <span class="tab-label">
              <el-icon><Document /></el-icon>
              <span>病史记录</span>
            </span>
          </template>
          <div class="medical-header">
            <el-button type="primary" size="default" @click="showAddMedicalHistory">
              <el-icon><Plus /></el-icon>
              <span>添加病史</span>
            </el-button>
          </div>
          <div v-if="medicalHistories.length > 0" class="medical-timeline">
            <el-timeline>
              <el-timeline-item
                v-for="item in medicalHistories"
                :key="item.history_id"
                :timestamp="item.diagnosis_date"
                placement="top"
              >
                <el-card class="medical-card" shadow="hover">
                  <template #header>
                    <div class="medical-card-header">
                      <span class="disease-name">{{ item.disease_name }}</span>
                      <el-tag :type="item.status === 'active' ? 'warning' : 'success'" size="default" round>
                        {{ item.status === 'active' ? '治疗中' : '已治愈' }}
                      </el-tag>
                    </div>
                  </template>
                  <div class="medical-content">
                    <p class="medical-item">
                      <span class="label">治疗方案：</span>
                      <span class="value">{{ item.treatment }}</span>
                    </p>
                    <p v-if="item.notes" class="medical-item">
                      <span class="label">备注：</span>
                      <span class="value">{{ item.notes }}</span>
                    </p>
                  </div>
                  <div class="medical-actions">
                    <el-button size="small" @click="editMedicalHistory(item)" link>
                      <el-icon><Edit /></el-icon>
                      <span>编辑</span>
                    </el-button>
                    <el-button size="small" type="danger" @click="deleteMedicalHistory(item.history_id)" link>
                      <el-icon><Delete /></el-icon>
                      <span>删除</span>
                    </el-button>
                  </div>
                </el-card>
              </el-timeline-item>
            </el-timeline>
          </div>
          <el-empty v-else description="暂无病史记录" :image-size="120" />
        </el-tab-pane>
      </el-tabs>
    </el-dialog>

    <!-- 添加/编辑病史对话框 -->
    <el-dialog
      v-model="medicalDialogVisible"
      :title="isEditMedical ? '编辑病史' : '添加病史'"
      width="550px"
      class="medical-dialog"
    >
      <el-form :model="medicalForm" label-width="100px" class="medical-form">
        <el-form-item label="疾病名称">
          <el-input v-model="medicalForm.disease_name" placeholder="请输入疾病名称" size="large" />
        </el-form-item>
        <el-form-item label="诊断日期">
          <el-date-picker
            v-model="medicalForm.diagnosis_date"
            type="date"
            style="width: 100%;"
            size="large"
          />
        </el-form-item>
        <el-form-item label="治疗方案">
          <el-input v-model="medicalForm.treatment" type="textarea" :rows="3" size="large" />
        </el-form-item>
        <el-form-item label="状态">
          <el-radio-group v-model="medicalForm.status" size="large">
            <el-radio-button label="active">治疗中</el-radio-button>
            <el-radio-button label="cured">已治愈</el-radio-button>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="medicalForm.notes" type="textarea" :rows="2" size="large" />
        </el-form-item>
      </el-form>
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="medicalDialogVisible = false" size="large">取消</el-button>
          <el-button type="primary" @click="submitMedicalHistory" size="large">确定</el-button>
        </div>
      </template>
    </el-dialog>

    <!-- CSV导入对话框 -->
    <el-dialog
      v-model="importDialogVisible"
      title="批量导入居民数据"
      width="550px"
      class="import-dialog"
    >
      <el-alert type="info" :closable="false" class="import-alert">
        <template #title>
          <div class="alert-title">
            <el-icon><InfoFilled /></el-icon>
            <span>文件格式要求</span>
          </div>
        </template>
        <p class="alert-text">第一行：姓名,性别,年龄,身份证号,联系电话,家庭地址,紧急联系人,紧急联系电话</p>
        <p class="alert-text">从第二行开始为数据行</p>
      </el-alert>
      <div class="template-download">
        <el-link type="primary" @click="downloadTemplate" :underline="false">
          <el-icon><Download /></el-icon>
          <span>下载CSV模板</span>
        </el-link>
      </div>
      <el-divider />
      <el-upload
        ref="uploadRef"
        :auto-upload="false"
        :limit="1"
        accept=".csv"
        :on-change="handleFileChange"
        :file-list="fileList"
        drag
        class="upload-area"
      >
        <el-icon class="upload-icon"><UploadFilled /></el-icon>
        <div class="upload-text">
          将文件拖到此处，或<em>点击上传</em>
        </div>
        <template #tip>
          <div class="upload-tip">只能上传 csv 文件</div>
        </template>
      </el-upload>
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="importDialogVisible = false" size="large">取消</el-button>
          <el-button type="primary" @click="handleImport" :loading="importing" size="large">
            <el-icon v-if="!importing"><Upload /></el-icon>
            <span>{{ importing ? '导入中...' : '开始导入' }}</span>
          </el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { residentApi, healthCheckApi, medicalHistoryApi } from '../api'

const tableData = ref([])
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
const dialogVisible = ref(false)
const detailDialogVisible = ref(false)
const medicalDialogVisible = ref(false)
const isEdit = ref(false)
const isEditMedical = ref(false)
const editId = ref(null)
const editMedicalId = ref(null)
const importDialogVisible = ref(false)
const importing = ref(false)
const fileList = ref([])
const selectedFile = ref(null)
const uploadRef = ref(null)
const searchQuery = ref('')
const activeTab = ref('basic')
const currentResident = ref({})
const healthRecords = ref([])
const medicalHistories = ref([])
const formRef = ref(null)

const form = ref({
  name: '',
  gender: '男',
  age: 0,
  birth_date: null,
  id_card: '',
  phone: '',
  address: '',
  emergency_contact: '',
  emergency_phone: ''
})

const medicalForm = ref({
  resident_id: null,
  disease_name: '',
  diagnosis_date: null,
  treatment: '',
  status: 'active',
  notes: ''
})

const formRules = {
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  gender: [{ required: true, message: '请选择性别', trigger: 'change' }],
  age: [{ required: true, message: '请输入年龄', trigger: 'blur' }],
  id_card: [
    { required: true, message: '请输入身份证号', trigger: 'blur' },
    { pattern: /^[1-9]\d{5}(18|19|20)\d{2}(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])\d{3}[\dXx]$/, message: '身份证号格式不正确', trigger: 'blur' }
  ],
  phone: [
    { required: true, message: '请输入联系电话', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '手机号格式不正确', trigger: 'blur' }
  ]
}

// 获取健康状态
const getHealthStatus = (row) => {
  // 这里可以根据最近的健康检测数据判断
  return '正常'
}

const getHealthStatusType = (row) => {
  return 'success'
}

const loadData = async () => {
  try {
    const res = await residentApi.getList({
      page: currentPage.value,
      per_page: pageSize.value,
      search: searchQuery.value
    })
    tableData.value = res.data.data
    total.value = res.data.total
  } catch (error) {
    ElMessage.error('加载数据失败')
  }
}

const handleSearch = () => {
  currentPage.value = 1
  loadData()
}

const handleExport = async () => {
  try {
    const response = await residentApi.exportCsv()
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `residents_${new Date().getTime()}.csv`)
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
    ElMessage.success('导出成功')
  } catch (error) {
    ElMessage.error('导出失败')
  }
}

const showImportDialog = () => {
  fileList.value = []
  selectedFile.value = null
  importDialogVisible.value = true
}

const handleFileChange = (file) => {
  selectedFile.value = file.raw
}

const downloadTemplate = () => {
  const template = '姓名,性别,年龄,身份证号,联系电话,家庭地址,紧急联系人,紧急联系电话\n张三,男,65,110101195801011234,13800138001,朝阳区1号楼,张小明,13800138002'
  const blob = new Blob(['﻿' + template], { type: 'text/csv;charset=utf-8;' })
  const url = window.URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.setAttribute('download', '居民档案导入模板.csv')
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  window.URL.revokeObjectURL(url)
}

const handleImport = async () => {
  if (!selectedFile.value) {
    ElMessage.warning('请选择要导入的CSV文件')
    return
  }
  importing.value = true
  try {
    const response = await residentApi.importCsv(selectedFile.value)
    if (response.data.code === 200) {
      ElMessage.success(response.data.message)
      importDialogVisible.value = false
      loadData()
    } else {
      ElMessage.error(response.data.message)
    }
  } catch (error) {
    ElMessage.error('导入失败')
  } finally {
    importing.value = false
  }
}

const showAddDialog = () => {
  isEdit.value = false
  form.value = {
    name: '',
    gender: '男',
    age: 0,
    birth_date: null,
    id_card: '',
    phone: '',
    address: '',
    emergency_contact: '',
    emergency_phone: ''
  }
  dialogVisible.value = true
}

const showEditDialog = (row) => {
  isEdit.value = true
  editId.value = row.resident_id
  form.value = { ...row }
  dialogVisible.value = true
}

const handleSubmit = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    try {
      if (isEdit.value) {
        await residentApi.update(editId.value, form.value)
        ElMessage.success('更新成功')
      } else {
        await residentApi.create(form.value)
        ElMessage.success('添加成功')
      }
      dialogVisible.value = false
      loadData()
    } catch (error) {
      ElMessage.error('操作失败')
    }
  })
}

const handleDelete = async (id) => {
  try {
    await ElMessageBox.confirm('删除后将同时删除该居民的所有相关数据（健康检测、病史等），确定删除吗？', '警告', {
      type: 'warning',
      confirmButtonText: '确定删除',
      cancelButtonText: '取消'
    })
    await residentApi.delete(id)
    ElMessage.success('删除成功')
    loadData()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

// 查看详情
const viewDetail = async (row) => {
  currentResident.value = row
  activeTab.value = 'basic'
  detailDialogVisible.value = true

  // 加载健康数据
  try {
    const res = await healthCheckApi.getList({ resident_id: row.resident_id, per_page: 10 })
    healthRecords.value = res.data.data
  } catch (error) {
    console.error('加载健康数据失败', error)
  }

  // 加载病史记录
  try {
    const res = await medicalHistoryApi.getList({ resident_id: row.resident_id, per_page: 100 })
    medicalHistories.value = res.data.data
  } catch (error) {
    console.error('加载病史记录失败', error)
  }
}

// 查看病史
const viewHistory = async (row) => {
  currentResident.value = row
  activeTab.value = 'medical'
  detailDialogVisible.value = true

  try {
    const res = await medicalHistoryApi.getList({ resident_id: row.resident_id, per_page: 100 })
    medicalHistories.value = res.data.data
  } catch (error) {
    ElMessage.error('加载病史记录失败')
  }
}

// 添加病史
const showAddMedicalHistory = () => {
  isEditMedical.value = false
  medicalForm.value = {
    resident_id: currentResident.value.resident_id,
    disease_name: '',
    diagnosis_date: null,
    treatment: '',
    status: 'active',
    notes: ''
  }
  medicalDialogVisible.value = true
}

// 编辑病史
const editMedicalHistory = (item) => {
  isEditMedical.value = true
  editMedicalId.value = item.history_id
  medicalForm.value = { ...item }
  medicalDialogVisible.value = true
}

// 提交病史
const submitMedicalHistory = async () => {
  try {
    if (isEditMedical.value) {
      await medicalHistoryApi.update(editMedicalId.value, medicalForm.value)
      ElMessage.success('更新成功')
    } else {
      await medicalHistoryApi.create(medicalForm.value)
      ElMessage.success('添加成功')
    }
    medicalDialogVisible.value = false
    // 重新加载病史
    const res = await medicalHistoryApi.getList({ resident_id: currentResident.value.resident_id, per_page: 100 })
    medicalHistories.value = res.data.data
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

// 删除病史
const deleteMedicalHistory = async (id) => {
  try {
    await ElMessageBox.confirm('确定删除该病史记录吗？', '提示', { type: 'warning' })
    await medicalHistoryApi.delete(id)
    ElMessage.success('删除成功')
    // 重新加载病史
    const res = await medicalHistoryApi.getList({ resident_id: currentResident.value.resident_id, per_page: 100 })
    medicalHistories.value = res.data.data
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

const handlePageChange = (page) => {
  currentPage.value = page
  loadData()
}

onMounted(loadData)
</script>

<style scoped>
.residents-container {
  padding: var(--spacing-lg);
  background: var(--color-background);
  min-height: 100vh;
}

/* 页面标题 */
.page-header {
  margin-bottom: var(--spacing-xl);
}

.header-content {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xs);
}

.page-title {
  font-size: var(--font-size-3xl);
  font-weight: var(--font-weight-bold);
  color: var(--color-text-primary);
  margin: 0;
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
}

.page-title::before {
  content: '';
  display: block;
  width: 4px;
  height: 32px;
  background: var(--color-primary);
  border-radius: var(--radius-sm);
}

.page-subtitle {
  font-size: var(--font-size-base);
  color: var(--color-text-secondary);
  margin: 0;
  padding-left: 20px;
}

/* 统计卡片 */
.stats-row {
  margin-bottom: var(--spacing-xl);
}

.stat-card {
  position: relative;
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
  padding: var(--spacing-lg);
  border-radius: var(--radius-lg);
  overflow: hidden;
  transition: all var(--transition-base);
  cursor: pointer;
  color: white;
  box-shadow: var(--shadow-md);
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-lg);
}

.stat-card-primary {
  background: linear-gradient(135deg, var(--color-primary) 0%, var(--color-primary-dark) 100%);
}

.stat-card-success {
  background: linear-gradient(135deg, #10B981 0%, #059669 100%);
}

.stat-card-warning {
  background: linear-gradient(135deg, #F59E0B 0%, #D97706 100%);
}

.stat-card-info {
  background: linear-gradient(135deg, #3B82F6 0%, #2563EB 100%);
}

.stat-icon-wrapper {
  width: 56px;
  height: 56px;
  border-radius: var(--radius-md);
  background: rgba(255, 255, 255, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat-icon {
  font-size: 28px;
}

.stat-content {
  flex: 1;
}

.stat-label {
  font-size: var(--font-size-sm);
  margin: 0 0 4px 0;
  opacity: 0.9;
}

.stat-value {
  font-size: var(--font-size-3xl);
  font-weight: var(--font-weight-bold);
  margin: 0;
  line-height: 1;
}

.stat-decoration {
  position: absolute;
  top: -20px;
  right: -20px;
  width: 100px;
  height: 100px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(255,255,255,0.15) 0%, transparent 70%);
  pointer-events: none;
}

/* 操作栏 */
.operation-card {
  margin-bottom: var(--spacing-lg);
  border-radius: var(--radius-lg);
  border: 1px solid var(--color-border-light);
}

.operation-card :deep(.el-card__body) {
  padding: var(--spacing-lg);
}

.operation-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: var(--spacing-lg);
  flex-wrap: wrap;
}

.operation-buttons {
  display: flex;
  gap: var(--spacing-sm);
  flex-wrap: wrap;
}

.search-wrapper {
  flex: 1;
  max-width: 400px;
  min-width: 280px;
}

.search-input :deep(.el-input__wrapper) {
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-sm);
}

/* 表格卡片 */
.table-card {
  border-radius: var(--radius-lg);
  border: 1px solid var(--color-border-light);
  box-shadow: var(--shadow-sm);
}

.table-card :deep(.el-card__body) {
  padding: 0;
}

.residents-table {
  border-radius: var(--radius-lg);
}

.residents-table :deep(.el-table__header) {
  background: var(--color-gray-50);
}

.residents-table :deep(.el-table__header th) {
  background: var(--color-gray-50);
  color: var(--color-text-primary);
  font-weight: var(--font-weight-semibold);
  border-bottom: 2px solid var(--color-border);
}

.residents-table :deep(.el-table__body tr:hover > td) {
  background: var(--color-surface-hover) !important;
}

.residents-table :deep(.el-table__row) {
  transition: all var(--transition-fast);
}

/* 表格单元格 */
.name-cell {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
}

.avatar {
  background: linear-gradient(135deg, var(--color-primary) 0%, var(--color-primary-dark) 100%);
  color: white;
  font-weight: var(--font-weight-semibold);
  flex-shrink: 0;
}

.name-text {
  font-weight: var(--font-weight-medium);
  color: var(--color-text-primary);
}

.age-text {
  font-weight: var(--font-weight-medium);
}

.health-value {
  font-weight: var(--font-weight-medium);
  color: var(--color-text-primary);
}

.action-buttons {
  display: flex;
  gap: var(--spacing-xs);
  justify-content: center;
  flex-wrap: wrap;
}

/* 分页 */
.pagination-wrapper {
  display: flex;
  justify-content: center;
  padding: var(--spacing-lg);
  border-top: 1px solid var(--color-border-light);
}

/* 对话框 */
.resident-dialog :deep(.el-dialog) {
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-xl);
}

.resident-dialog :deep(.el-dialog__header) {
  padding: var(--spacing-xl);
  border-bottom: 1px solid var(--color-border);
}

.resident-dialog :deep(.el-dialog__body) {
  padding: var(--spacing-xl);
}

.resident-form :deep(.el-form-item) {
  margin-bottom: var(--spacing-lg);
}

.resident-form :deep(.el-input__wrapper),
.resident-form :deep(.el-textarea__inner) {
  border-radius: var(--radius-md);
}

.dialog-footer {
  display: flex;
  gap: var(--spacing-sm);
  justify-content: flex-end;
}

/* 详情对话框 */
.detail-dialog :deep(.el-dialog) {
  border-radius: var(--radius-xl);
}

.detail-tabs :deep(.el-tabs__header) {
  margin-bottom: var(--spacing-lg);
}

.tab-label {
  display: flex;
  align-items: center;
  gap: var(--spacing-xs);
}

.detail-descriptions {
  border-radius: var(--radius-md);
}

.detail-descriptions :deep(.desc-label) {
  background: var(--color-gray-50);
  font-weight: var(--font-weight-semibold);
}

.desc-value {
  color: var(--color-text-primary);
  font-weight: var(--font-weight-medium);
}

.health-records-table {
  border-radius: var(--radius-md);
}

/* 病史记录 */
.medical-header {
  margin-bottom: var(--spacing-lg);
}

.medical-timeline {
  padding: var(--spacing-md) 0;
}

.medical-card {
  border-radius: var(--radius-md);
  border: 1px solid var(--color-border-light);
  transition: all var(--transition-base);
}

.medical-card:hover {
  border-color: var(--color-primary);
  box-shadow: var(--shadow-md);
}

.medical-card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.disease-name {
  font-weight: var(--font-weight-semibold);
  font-size: var(--font-size-lg);
  color: var(--color-text-primary);
}

.medical-content {
  padding: var(--spacing-md) 0;
}

.medical-item {
  margin: var(--spacing-sm) 0;
  line-height: var(--line-height-relaxed);
}

.medical-item .label {
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-secondary);
}

.medical-item .value {
  color: var(--color-text-primary);
}

.medical-actions {
  display: flex;
  gap: var(--spacing-sm);
  padding-top: var(--spacing-sm);
  border-top: 1px solid var(--color-border-light);
}

/* 导入对话框 */
.import-dialog :deep(.el-dialog) {
  border-radius: var(--radius-xl);
}

.import-alert {
  border-radius: var(--radius-md);
  margin-bottom: var(--spacing-lg);
}

.alert-title {
  display: flex;
  align-items: center;
  gap: var(--spacing-xs);
  font-weight: var(--font-weight-semibold);
}

.alert-text {
  margin: var(--spacing-xs) 0;
  font-size: var(--font-size-sm);
}

.template-download {
  text-align: center;
  margin-bottom: var(--spacing-md);
}

.upload-area {
  margin-top: var(--spacing-md);
}

.upload-area :deep(.el-upload-dragger) {
  border-radius: var(--radius-md);
  border: 2px dashed var(--color-border);
  transition: all var(--transition-base);
}

.upload-area :deep(.el-upload-dragger:hover) {
  border-color: var(--color-primary);
  background: var(--color-primary-bg);
}

.upload-icon {
  font-size: 48px;
  color: var(--color-primary);
  margin-bottom: var(--spacing-md);
}

.upload-text {
  font-size: var(--font-size-base);
  color: var(--color-text-secondary);
}

.upload-text em {
  color: var(--color-primary);
  font-style: normal;
}

.upload-tip {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  text-align: center;
  margin-top: var(--spacing-sm);
}

/* 响应式 */
@media (max-width: 768px) {
  .residents-container {
    padding: var(--spacing-md);
  }

  .page-title {
    font-size: var(--font-size-2xl);
  }

  .stats-row :deep(.el-col) {
    margin-bottom: var(--spacing-md);
  }

  .operation-bar {
    flex-direction: column;
    align-items: stretch;
  }

  .operation-buttons {
    flex-direction: column;
  }

  .search-wrapper {
    max-width: 100%;
  }

  .action-buttons {
    flex-direction: column;
    gap: 4px;
  }
}

/* 动画 */
.stat-card,
.medical-card {
  animation: health-fade-in 0.3s ease-out;
}

@keyframes health-fade-in {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>
