<template>
  <div class="health-checks-container">
    <!-- 页面标题 -->
    <div class="page-header">
      <div class="header-content">
        <h1 class="page-title">日常健康检测管理</h1>
        <p class="page-subtitle">记录和追踪居民健康指标变化</p>
      </div>
    </div>

    <!-- 个性化欢迎信息 -->
    <el-alert
      :closable="false"
      class="welcome-alert"
      :type="needCheck ? 'warning' : 'info'"
    >
      <template #title>
        <div class="alert-title">
          <el-icon><UserFilled /></el-icon>
          <span>{{ welcomeMessage }}</span>
        </div>
      </template>
      <template #default>
        <div v-if="currentUserRole === 'resident'" class="alert-content">
          <div class="last-check">
            <span class="label">最近一次检测：</span>
            <span class="value">{{ lastCheckDate || '暂无记录' }}</span>
          </div>
          <el-tag v-if="needCheck" type="warning" size="default" round class="check-reminder">
            <el-icon><Warning /></el-icon>
            <span>建议进行健康检测（已超过7天）</span>
          </el-tag>
        </div>
        <div v-else class="alert-content">
          <div class="stats-inline">
            <div class="stat-inline-item">
              <el-icon class="stat-inline-icon"><Document /></el-icon>
              <span>总记录数：<strong>{{ total }}</strong> 条</span>
            </div>
            <div class="stat-inline-item">
              <el-icon class="stat-inline-icon"><User /></el-icon>
              <span>居民数：<strong>{{ residents.length }}</strong> 人</span>
            </div>
          </div>
        </div>
      </template>
    </el-alert>

    <!-- 健康趋势图表 -->
    <el-card class="trend-card" shadow="never" v-if="showTrendChart">
      <template #header>
        <div class="trend-header">
          <div class="trend-title">
            <el-icon class="title-icon"><TrendCharts /></el-icon>
            <span class="title-text">健康趋势分析</span>
          </div>
          <div class="trend-controls">
            <el-select
              v-model="selectedResident"
              placeholder="选择居民"
              size="default"
              class="resident-select"
              @change="loadTrendData"
            >
              <el-option
                v-for="r in residents"
                :key="r.resident_id"
                :label="r.name"
                :value="r.resident_id"
              >
                <span class="resident-option">
                  <el-icon><User /></el-icon>
                  <span>{{ r.name }}</span>
                </span>
              </el-option>
            </el-select>
            <el-radio-group v-model="trendRange" @change="loadTrendData" size="default" class="range-selector">
              <el-radio-button label="7">7天</el-radio-button>
              <el-radio-button label="30">30天</el-radio-button>
              <el-radio-button label="90">3个月</el-radio-button>
              <el-radio-button label="365">1年</el-radio-button>
            </el-radio-group>
          </div>
        </div>
      </template>
      <div ref="trendChart" class="chart-container"></div>
    </el-card>

    <!-- 操作栏 -->
    <el-card class="operation-card" shadow="never">
      <div class="operation-bar">
        <div class="operation-buttons">
          <el-button type="primary" @click="showAddDialog" size="large">
            <el-icon><Plus /></el-icon>
            <span>录入检测结果</span>
          </el-button>
          <el-button type="success" @click="handleExport" size="large">
            <el-icon><Download /></el-icon>
            <span>导出CSV</span>
          </el-button>
          <el-button type="info" @click="showImportDialog" size="large">
            <el-icon><Upload /></el-icon>
            <span>批量导入</span>
          </el-button>
          <el-button type="warning" @click="generateReport" size="large" v-if="currentUserRole !== 'resident'">
            <el-icon><Document /></el-icon>
            <span>生成健康报告</span>
          </el-button>
          <el-button @click="showTrendChart = !showTrendChart" size="large">
            <el-icon v-if="showTrendChart"><Hide /></el-icon>
            <el-icon v-else><View /></el-icon>
            <span>{{ showTrendChart ? '隐藏' : '显示' }}趋势图</span>
          </el-button>
        </div>
        <div class="filter-wrapper">
          <el-select
            v-model="filterResidentId"
            placeholder="选择居民筛选"
            size="large"
            clearable
            @change="handleFilter"
            class="filter-select"
          >
            <el-option label="全部居民" :value="null" />
            <el-option
              v-for="r in residents"
              :key="r.resident_id"
              :label="`${r.name} (ID:${r.resident_id})`"
              :value="r.resident_id"
            />
          </el-select>
        </div>
      </div>
    </el-card>

    <!-- 检测记录列表 -->
    <el-card class="table-card" shadow="never">
      <el-table :data="tableData" class="health-table" stripe>
        <el-table-column prop="check_id" label="ID" width="80" align="center" />
        <el-table-column prop="resident_name" label="居民姓名" width="140" v-if="currentUserRole !== 'resident'">
          <template #default="scope">
            <div class="resident-cell">
              <el-icon class="resident-icon"><User /></el-icon>
              <span>{{ scope.row.resident_name }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="血压(mmHg)" width="140" align="center">
          <template #default="scope">
            <div class="bp-value">
              <span :class="getBPClass(scope.row.blood_pressure_systolic, 'systolic')">
                {{ scope.row.blood_pressure_systolic }}
              </span>
              <span class="separator">/</span>
              <span :class="getBPClass(scope.row.blood_pressure_diastolic, 'diastolic')">
                {{ scope.row.blood_pressure_diastolic }}
              </span>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="血糖(mmol/L)" width="130" align="center">
          <template #default="scope">
            <el-tag
              :type="getBSClass(scope.row.blood_sugar) ? 'warning' : 'success'"
              size="default"
              effect="plain"
              round
            >
              {{ scope.row.blood_sugar }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="体温(°C)" width="110" align="center">
          <template #default="scope">
            <el-tag
              :type="getTempClass(scope.row.temperature) ? 'warning' : 'success'"
              size="default"
              effect="plain"
              round
            >
              {{ scope.row.temperature }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="心率(次/分)" width="120" align="center">
          <template #default="scope">
            <el-tag
              :type="getHRClass(scope.row.heart_rate) ? 'warning' : 'success'"
              size="default"
              effect="plain"
              round
            >
              {{ scope.row.heart_rate }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="check_date" label="检测时间" width="180" />
        <el-table-column label="操作" width="180" fixed="right" align="center">
          <template #default="scope">
            <div class="action-buttons">
              <el-button size="small" type="warning" @click="showEditDialog(scope.row)" link>
                <el-icon><Edit /></el-icon>
                <span>编辑</span>
              </el-button>
              <el-button size="small" type="danger" @click="handleDelete(scope.row.check_id)" link>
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
          layout="total, prev, pager, next"
          :total="total"
          background
        />
      </div>
    </el-card>

    <!-- 录入/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑检测记录' : '录入检测结果'"
      width="650px"
      class="health-dialog"
      :close-on-click-modal="false"
    >
      <el-form :model="form" label-width="150px" :rules="formRules" ref="formRef" class="health-form">
        <el-form-item label="选择居民" prop="resident_id">
          <el-select
            v-model="form.resident_id"
            placeholder="请选择居民"
            filterable
            size="large"
            style="width: 100%;"
          >
            <el-option
              v-for="r in residents"
              :key="r.resident_id"
              :label="`${r.name} - ${r.phone}`"
              :value="r.resident_id"
            >
              <span class="resident-option">
                <el-icon><User /></el-icon>
                <span>{{ r.name }}</span>
                <span class="resident-phone">{{ r.phone }}</span>
              </span>
            </el-option>
          </el-select>
        </el-form-item>

        <el-divider content-position="left">
          <el-icon><DataLine /></el-icon>
          <span style="margin-left: 8px;">健康指标</span>
        </el-divider>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="收缩压(mmHg)" prop="blood_pressure_systolic">
              <el-input-number
                v-model="form.blood_pressure_systolic"
                :min="0"
                :max="300"
                :precision="1"
                size="large"
                style="width: 100%;"
              />
              <div class="form-hint">正常范围：90-140</div>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="舒张压(mmHg)" prop="blood_pressure_diastolic">
              <el-input-number
                v-model="form.blood_pressure_diastolic"
                :min="0"
                :max="200"
                :precision="1"
                size="large"
                style="width: 100%;"
              />
              <div class="form-hint">正常范围：60-90</div>
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="血糖(mmol/L)" prop="blood_sugar">
              <el-input-number
                v-model="form.blood_sugar"
                :min="0"
                :max="30"
                :precision="2"
                :step="0.1"
                size="large"
                style="width: 100%;"
              />
              <div class="form-hint">正常范围：3.9-6.1</div>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="体温(°C)" prop="temperature">
              <el-input-number
                v-model="form.temperature"
                :min="30"
                :max="45"
                :precision="1"
                :step="0.1"
                size="large"
                style="width: 100%;"
              />
              <div class="form-hint">正常范围：36.0-37.3</div>
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="心率(次/分)" prop="heart_rate">
          <el-input-number
            v-model="form.heart_rate"
            :min="0"
            :max="300"
            size="large"
            style="width: 100%;"
          />
          <div class="form-hint">正常范围：60-100</div>
        </el-form-item>

        <el-form-item label="备注">
          <el-input v-model="form.notes" type="textarea" :rows="3" size="large" placeholder="可选填写检测备注信息" />
        </el-form-item>
      </el-form>
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="dialogVisible = false" size="large">取消</el-button>
          <el-button type="primary" @click="handleSubmit" :loading="submitting" size="large">
            <el-icon><Check /></el-icon>
            <span>{{ submitting ? '提交中...' : '确定' }}</span>
          </el-button>
        </div>
      </template>
    </el-dialog>

    <!-- 批量导入对话框 -->
    <el-dialog
      v-model="importVisible"
      title="批量导入检测数据"
      width="650px"
      class="import-dialog"
    >
      <el-alert type="info" :closable="false" class="import-alert">
        <template #title>
          <div class="alert-title">
            <el-icon><InfoFilled /></el-icon>
            <span>导入说明</span>
          </div>
        </template>
        <div class="alert-content">
          <p>1. 请下载模板文件，按照格式填写数据</p>
          <p>2. Excel列：居民ID、收缩压、舒张压、血糖、体温、心率、备注</p>
          <p>3. 支持 .xlsx 和 .csv 格式</p>
        </div>
      </el-alert>

      <div class="template-download">
        <el-button type="primary" @click="downloadTemplate" size="large">
          <el-icon><Download /></el-icon>
          <span>下载Excel模板</span>
        </el-button>
      </div>

      <el-divider />

      <el-upload
        class="upload-area"
        drag
        :auto-upload="false"
        :on-change="handleFileChange"
        :limit="1"
        accept=".xlsx,.xls,.csv"
      >
        <el-icon class="upload-icon"><UploadFilled /></el-icon>
        <div class="upload-text">
          拖拽文件到此处或 <em>点击上传</em>
        </div>
        <template #tip>
          <div class="upload-tip">
            支持 .xlsx / .xls / .csv 格式文件
          </div>
        </template>
      </el-upload>

      <template #footer>
        <div class="dialog-footer">
          <el-button @click="importVisible = false" size="large">取消</el-button>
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
import { ref, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { healthCheckApi, residentApi } from '../api'
import * as echarts from 'echarts'
import * as XLSX from 'xlsx'

const tableData = ref([])
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
const dialogVisible = ref(false)
const importVisible = ref(false)
const isEdit = ref(false)
const editId = ref(null)
const filterResidentId = ref(null)
const residents = ref([])
const submitting = ref(false)
const importing = ref(false)
const formRef = ref(null)
const uploadFile = ref(null)

const currentUserRole = ref('')
const currentUserId = ref(null)
const lastCheckDate = ref('')
const needCheck = ref(false)

// 趋势图相关
const showTrendChart = ref(true)
const trendChart = ref(null)
const trendRange = ref('30')
const selectedResident = ref(null)
let chartInstance = null

const form = ref({
  resident_id: null,
  blood_pressure_systolic: null,
  blood_pressure_diastolic: null,
  blood_sugar: null,
  temperature: null,
  heart_rate: null,
  notes: ''
})

const formRules = {
  resident_id: [{ required: true, message: '请选择居民', trigger: 'change' }],
  blood_pressure_systolic: [{ required: true, message: '请输入收缩压', trigger: 'blur' }],
  blood_pressure_diastolic: [{ required: true, message: '请输入舒张压', trigger: 'blur' }],
  blood_sugar: [{ required: true, message: '请输入血糖', trigger: 'blur' }],
  temperature: [{ required: true, message: '请输入体温', trigger: 'blur' }]
}

const welcomeMessage = computed(() => {
  if (currentUserRole.value === 'resident') {
    return '您的健康检测记录'
  }
  return '健康检测数据管理'
})

onMounted(async () => {
  const userStr = localStorage.getItem('user')
  if (userStr) {
    const user = JSON.parse(userStr)
    currentUserRole.value = user.role
    currentUserId.value = user.user_id
  }

  await loadResidents()
  await loadData()

  if (currentUserRole.value === 'resident' && residents.value.length > 0) {
    selectedResident.value = residents.value[0].resident_id
    checkLastCheckDate()
  } else if (residents.value.length > 0) {
    selectedResident.value = residents.value[0].resident_id
  }

  if (showTrendChart.value && selectedResident.value) {
    await loadTrendData()
  }
})

const loadResidents = async () => {
  try {
    const res = await residentApi.getList({ per_page: 1000 })
    residents.value = res.data.data
  } catch (error) {
    console.error('加载居民列表失败')
  }
}

const loadData = async () => {
  try {
    const params = {
      page: currentPage.value,
      per_page: pageSize.value,
      resident_id: filterResidentId.value
    }

    if (currentUserRole.value === 'resident') {
      params.resident_id = currentUserId.value
    }

    const res = await healthCheckApi.getList(params)
    tableData.value = res.data.data
    total.value = res.data.total
  } catch (error) {
    ElMessage.error('加载数据失败')
  }
}

const checkLastCheckDate = async () => {
  try {
    const res = await healthCheckApi.getList({
      resident_id: selectedResident.value,
      per_page: 1
    })
    if (res.data.data.length > 0) {
      lastCheckDate.value = res.data.data[0].check_date
      const lastDate = new Date(lastCheckDate.value)
      const daysDiff = Math.floor((new Date() - lastDate) / (1000 * 60 * 60 * 24))
      needCheck.value = daysDiff > 7
    }
  } catch (error) {
    console.error('检查最后检测时间失败')
  }
}

const loadTrendData = async () => {
  try {
    if (!selectedResident.value) return

    const res = await healthCheckApi.getList({
      resident_id: selectedResident.value,
      per_page: parseInt(trendRange.value) * 2
    })

    const data = res.data.data.reverse()
    const dates = data.map(d => d.check_date.substring(0, 10))
    const bpSystolic = data.map(d => d.blood_pressure_systolic)
    const bpDiastolic = data.map(d => d.blood_pressure_diastolic)
    const bloodSugar = data.map(d => d.blood_sugar)
    const temperature = data.map(d => d.temperature)
    const heartRate = data.map(d => d.heart_rate)

    drawChart(dates, bpSystolic, bpDiastolic, bloodSugar, temperature, heartRate)
  } catch (error) {
    console.error('加载趋势数据失败', error)
  }
}

const drawChart = (dates, bpSystolic, bpDiastolic, bloodSugar, temperature, heartRate) => {
  if (!trendChart.value) return

  if (chartInstance) {
    chartInstance.dispose()
  }

  chartInstance = echarts.init(trendChart.value)

  const option = {
    title: {
      text: '健康指标趋势',
      left: 'center',
      textStyle: {
        fontSize: 18,
        fontWeight: 600,
        color: '#1F2937'
      }
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross'
      },
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderColor: '#E5E7EB',
      borderWidth: 1,
      textStyle: {
        color: '#374151'
      },
      padding: 12,
      extraCssText: 'border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.1);'
    },
    legend: {
      data: ['收缩压', '舒张压', '血糖', '体温', '心率'],
      top: 40,
      textStyle: {
        fontSize: 14,
        color: '#4B5563'
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: 90,
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: dates,
      axisLine: {
        lineStyle: {
          color: '#E5E7EB'
        }
      },
      axisLabel: {
        color: '#6B7280',
        fontSize: 12
      }
    },
    yAxis: [
      {
        type: 'value',
        name: '血压/心率',
        position: 'left',
        axisLine: {
          lineStyle: {
            color: '#E5E7EB'
          }
        },
        axisLabel: {
          formatter: '{value}',
          color: '#6B7280',
          fontSize: 12
        },
        splitLine: {
          lineStyle: {
            color: '#F3F4F6',
            type: 'dashed'
          }
        }
      },
      {
        type: 'value',
        name: '血糖/体温',
        position: 'right',
        axisLine: {
          lineStyle: {
            color: '#E5E7EB'
          }
        },
        axisLabel: {
          formatter: '{value}',
          color: '#6B7280',
          fontSize: 12
        },
        splitLine: {
          show: false
        }
      }
    ],
    series: [
      {
        name: '收缩压',
        type: 'line',
        data: bpSystolic,
        smooth: true,
        itemStyle: { color: '#EF4444' },
        lineStyle: { width: 3 },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(239, 68, 68, 0.2)' },
              { offset: 1, color: 'rgba(239, 68, 68, 0.05)' }
            ]
          }
        },
        markLine: {
          data: [{ yAxis: 140, label: { formatter: '高压警戒线' } }],
          lineStyle: { color: '#EF4444', type: 'dashed', width: 2 },
          label: { color: '#EF4444', fontSize: 12 }
        }
      },
      {
        name: '舒张压',
        type: 'line',
        data: bpDiastolic,
        smooth: true,
        itemStyle: { color: '#F59E0B' },
        lineStyle: { width: 3 },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(245, 158, 11, 0.2)' },
              { offset: 1, color: 'rgba(245, 158, 11, 0.05)' }
            ]
          }
        },
        markLine: {
          data: [{ yAxis: 90, label: { formatter: '低压警戒线' } }],
          lineStyle: { color: '#F59E0B', type: 'dashed', width: 2 },
          label: { color: '#F59E0B', fontSize: 12 }
        }
      },
      {
        name: '血糖',
        type: 'line',
        yAxisIndex: 1,
        data: bloodSugar,
        smooth: true,
        itemStyle: { color: '#3B82F6' },
        lineStyle: { width: 3 },
        markLine: {
          data: [
            { yAxis: 3.9, label: { formatter: '低血糖' } },
            { yAxis: 6.1, label: { formatter: '高血糖' } }
          ],
          lineStyle: { color: '#3B82F6', type: 'dashed', width: 2 },
          label: { color: '#3B82F6', fontSize: 12 }
        }
      },
      {
        name: '体温',
        type: 'line',
        yAxisIndex: 1,
        data: temperature,
        smooth: true,
        itemStyle: { color: '#10B981' },
        lineStyle: { width: 3 }
      },
      {
        name: '心率',
        type: 'line',
        data: heartRate,
        smooth: true,
        itemStyle: { color: '#8B5CF6' },
        lineStyle: { width: 3 }
      }
    ]
  }

  chartInstance.setOption(option)

  // 响应式
  window.addEventListener('resize', () => {
    chartInstance && chartInstance.resize()
  })
}

const handleFilter = () => {
  currentPage.value = 1
  loadData()
}

const handleExport = async () => {
  try {
    const params = {}
    if (filterResidentId.value) {
      params.resident_id = filterResidentId.value
    }

    const res = await healthCheckApi.exportCsv(params)

    const url = window.URL.createObjectURL(new Blob([res.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `health_checks_${new Date().getTime()}.csv`)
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
  importVisible.value = true
  uploadFile.value = null
}

const downloadTemplate = () => {
  const template = [
    ['居民ID', '收缩压(mmHg)', '舒张压(mmHg)', '血糖(mmol/L)', '体温(°C)', '心率(次/分)', '备注'],
    [1, 120, 80, 5.5, 36.5, 75, '示例数据'],
    [2, 130, 85, 6.0, 36.8, 80, '示例数据']
  ]

  const ws = XLSX.utils.aoa_to_sheet(template)
  const wb = XLSX.utils.book_new()
  XLSX.utils.book_append_sheet(wb, ws, '检测数据')
  XLSX.writeFile(wb, '健康检测导入模板.xlsx')

  ElMessage.success('模板下载成功')
}

const handleFileChange = (file) => {
  uploadFile.value = file.raw
}

const handleImport = async () => {
  if (!uploadFile.value) {
    ElMessage.warning('请先选择文件')
    return
  }

  importing.value = true

  try {
    const reader = new FileReader()
    reader.onload = async (e) => {
      const data = new Uint8Array(e.target.result)
      const workbook = XLSX.read(data, { type: 'array' })
      const firstSheet = workbook.Sheets[workbook.SheetNames[0]]
      const jsonData = XLSX.utils.sheet_to_json(firstSheet, { header: 1 })

      // 跳过表头
      const records = jsonData.slice(1).filter(row => row.length > 0)

      let successCount = 0
      let failCount = 0

      for (const row of records) {
        try {
          const [resident_id, blood_pressure_systolic, blood_pressure_diastolic, blood_sugar, temperature, heart_rate, notes] = row

          await healthCheckApi.create({
            resident_id,
            blood_pressure_systolic,
            blood_pressure_diastolic,
            blood_sugar,
            temperature,
            heart_rate,
            notes: notes || ''
          })

          successCount++
        } catch (error) {
          failCount++
          console.error('导入行失败:', row, error)
        }
      }

      ElMessage.success(`导入完成！成功 ${successCount} 条，失败 ${failCount} 条`)
      importVisible.value = false
      loadData()
      loadTrendData()
    }

    reader.readAsArrayBuffer(uploadFile.value)
  } catch (error) {
    ElMessage.error('导入失败：' + error.message)
  } finally {
    importing.value = false
  }
}

const showAddDialog = () => {
  isEdit.value = false
  form.value = {
    resident_id: null,
    blood_pressure_systolic: null,
    blood_pressure_diastolic: null,
    blood_sugar: null,
    temperature: null,
    heart_rate: null,
    notes: ''
  }
  dialogVisible.value = true
}

const showEditDialog = (row) => {
  isEdit.value = true
  editId.value = row.check_id
  form.value = { ...row }
  dialogVisible.value = true
}

const handleSubmit = async () => {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (!valid) return

    submitting.value = true
    try {
      if (isEdit.value) {
        await healthCheckApi.update(editId.value, form.value)
        ElMessage.success('更新成功')
      } else {
        await healthCheckApi.create(form.value)
        ElMessage.success('录入成功')
      }

      dialogVisible.value = false
      loadData()
      loadTrendData()
    } catch (error) {
      ElMessage.error(isEdit.value ? '更新失败' : '录入失败')
    } finally {
      submitting.value = false
    }
  })
}

const handleDelete = async (id) => {
  try {
    await ElMessageBox.confirm('确定删除该检测记录吗？', '提示', { type: 'warning' })
    await healthCheckApi.delete(id)
    ElMessage.success('删除成功')
    loadData()
    loadTrendData()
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

const generateReport = async () => {
  if (!selectedResident.value) {
    ElMessage.warning('请先选择居民')
    return
  }

  try {
    ElMessage.info('正在生成健康报告，请稍候...')

    const res = await healthCheckApi.getReport(selectedResident.value, parseInt(trendRange.value))

    if (res.data.code === 200) {
      showReportDialog(res.data.data)
    } else {
      ElMessage.error(res.data.message || '生成报告失败')
    }
  } catch (error) {
    ElMessage.error('生成报告失败：' + (error.response?.data?.message || error.message))
  }
}

const showReportDialog = (reportData) => {
  // 创建报告HTML
  const reportHtml = `
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="UTF-8">
      <title>健康报告 - ${reportData.resident_info.name}</title>
      <style>
        body { font-family: Arial, sans-serif; padding: 40px; line-height: 1.6; }
        h1 { color: #409EFF; text-align: center; border-bottom: 2px solid #409EFF; padding-bottom: 10px; }
        h2 { color: #333; margin-top: 30px; border-left: 4px solid #409EFF; padding-left: 10px; }
        .info-section { background: #f5f7fa; padding: 15px; border-radius: 5px; margin: 20px 0; }
        .info-item { margin: 8px 0; }
        .info-label { font-weight: bold; color: #606266; display: inline-block; width: 120px; }
        .stat-table { width: 100%; border-collapse: collapse; margin: 20px 0; }
        .stat-table th, .stat-table td { border: 1px solid #ddd; padding: 12px; text-align: left; }
        .stat-table th { background-color: #409EFF; color: white; }
        .advice-item { background: #fff; border-left: 4px solid #67C23A; padding: 15px; margin: 10px 0; border-radius: 5px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        .advice-warning { border-left-color: #E6A23C; }
        .advice-category { font-weight: bold; color: #409EFF; margin-bottom: 5px; }
        .footer { margin-top: 40px; text-align: center; color: #909399; font-size: 12px; }
        .abnormal { color: #F56C6C; font-weight: bold; }
        .normal { color: #67C23A; font-weight: bold; }
      </style>
    </head>
    <body>
      <h1>健康检测报告</h1>

      <div class="info-section">
        <h2>基本信息</h2>
        <div class="info-item"><span class="info-label">姓名：</span>${reportData.resident_info.name}</div>
        <div class="info-item"><span class="info-label">性别：</span>${reportData.resident_info.gender}</div>
        <div class="info-item"><span class="info-label">年龄：</span>${reportData.resident_info.age}岁</div>
        <div class="info-item"><span class="info-label">联系电话：</span>${reportData.resident_info.phone}</div>
        <div class="info-item"><span class="info-label">地址：</span>${reportData.resident_info.address}</div>
      </div>

      <div class="info-section">
        <h2>报告周期</h2>
        <div class="info-item"><span class="info-label">统计周期：</span>${reportData.report_period.start_date} 至 ${reportData.report_period.end_date}</div>
        <div class="info-item"><span class="info-label">统计天数：</span>${reportData.report_period.days}天</div>
        <div class="info-item"><span class="info-label">检测次数：</span>${reportData.report_period.total_checks}次</div>
      </div>

      <h2>健康指标统计</h2>
      <table class="stat-table">
        <thead>
          <tr>
            <th>指标</th>
            <th>平均值</th>
            <th>最大值</th>
            <th>最小值</th>
            <th>异常次数</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>收缩压(mmHg)</td>
            <td>${reportData.statistics.blood_pressure_systolic.avg || '-'}</td>
            <td>${reportData.statistics.blood_pressure_systolic.max || '-'}</td>
            <td>${reportData.statistics.blood_pressure_systolic.min || '-'}</td>
            <td class="${reportData.statistics.blood_pressure_systolic.abnormal_count > 0 ? 'abnormal' : 'normal'}">
              ${reportData.statistics.blood_pressure_systolic.abnormal_count}次
            </td>
          </tr>
          <tr>
            <td>舒张压(mmHg)</td>
            <td>${reportData.statistics.blood_pressure_diastolic.avg || '-'}</td>
            <td>${reportData.statistics.blood_pressure_diastolic.max || '-'}</td>
            <td>${reportData.statistics.blood_pressure_diastolic.min || '-'}</td>
            <td class="${reportData.statistics.blood_pressure_diastolic.abnormal_count > 0 ? 'abnormal' : 'normal'}">
              ${reportData.statistics.blood_pressure_diastolic.abnormal_count}次
            </td>
          </tr>
          <tr>
            <td>血糖(mmol/L)</td>
            <td>${reportData.statistics.blood_sugar.avg || '-'}</td>
            <td>${reportData.statistics.blood_sugar.max || '-'}</td>
            <td>${reportData.statistics.blood_sugar.min || '-'}</td>
            <td class="${reportData.statistics.blood_sugar.abnormal_count > 0 ? 'abnormal' : 'normal'}">
              ${reportData.statistics.blood_sugar.abnormal_count}次
            </td>
          </tr>
          <tr>
            <td>体温(℃)</td>
            <td>${reportData.statistics.temperature.avg || '-'}</td>
            <td>${reportData.statistics.temperature.max || '-'}</td>
            <td>${reportData.statistics.temperature.min || '-'}</td>
            <td class="${reportData.statistics.temperature.abnormal_count > 0 ? 'abnormal' : 'normal'}">
              ${reportData.statistics.temperature.abnormal_count}次
            </td>
          </tr>
          <tr>
            <td>心率(次/分)</td>
            <td>${reportData.statistics.heart_rate.avg || '-'}</td>
            <td>${reportData.statistics.heart_rate.max || '-'}</td>
            <td>${reportData.statistics.heart_rate.min || '-'}</td>
            <td class="${reportData.statistics.heart_rate.abnormal_count > 0 ? 'abnormal' : 'normal'}">
              ${reportData.statistics.heart_rate.abnormal_count}次
            </td>
          </tr>
        </tbody>
      </table>

      <h2>健康建议</h2>
      ${reportData.health_advice.map(advice => `
        <div class="advice-item ${advice.level === 'warning' ? 'advice-warning' : ''}">
          <div class="advice-category">${advice.category}</div>
          <div>${advice.content}</div>
        </div>
      `).join('')}

      <div class="footer">
        <p>报告生成时间：${reportData.generated_at}</p>
        <p>社区健康管理系统</p>
      </div>
    </body>
    </html>
  `

  // 打开新窗口显示报告
  const printWindow = window.open('', '_blank')
  printWindow.document.write(reportHtml)
  printWindow.document.close()

  ElMessage.success('报告生成成功！')
}

// 异常值样式判断
const getBPClass = (value, type) => {
  if (type === 'systolic') {
    if (value >= 140) return 'text-danger'
    if (value < 90) return 'text-warning'
  } else {
    if (value >= 90) return 'text-danger'
    if (value < 60) return 'text-warning'
  }
  return ''
}

const getBSClass = (value) => {
  if (value < 3.9 || value > 6.1) return 'text-warning'
  return ''
}

const getTempClass = (value) => {
  if (value < 36.0 || value > 37.3) return 'text-warning'
  return ''
}

const getHRClass = (value) => {
  if (value < 60 || value > 100) return 'text-warning'
  return ''
}
</script>

<style scoped>
.health-checks-container {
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

/* 欢迎提示 */
.welcome-alert {
  margin-bottom: var(--spacing-xl);
  border-radius: var(--radius-lg);
  border: none;
}

.welcome-alert :deep(.el-alert__content) {
  padding: var(--spacing-md) 0;
}

.alert-title {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  font-weight: var(--font-weight-semibold);
  font-size: var(--font-size-lg);
}

.alert-content {
  margin-top: var(--spacing-sm);
  display: flex;
  align-items: center;
  gap: var(--spacing-lg);
  flex-wrap: wrap;
}

.last-check .label {
  color: var(--color-text-secondary);
  margin-right: var(--spacing-xs);
}

.last-check .value {
  font-weight: var(--font-weight-medium);
  color: var(--color-text-primary);
}

.check-reminder {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 8px 16px;
}

.stats-inline {
  display: flex;
  gap: var(--spacing-xl);
}

.stat-inline-item {
  display: flex;
  align-items: center;
  gap: var(--spacing-xs);
  color: var(--color-text-primary);
}

.stat-inline-icon {
  color: var(--color-primary);
}

/* 趋势图表卡片 */
.trend-card {
  margin-bottom: var(--spacing-lg);
  border-radius: var(--radius-lg);
  border: 1px solid var(--color-border-light);
  box-shadow: var(--shadow-sm);
}

.trend-card :deep(.el-card__header) {
  padding: var(--spacing-lg);
  border-bottom: 2px solid var(--color-border-light);
}

.trend-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: var(--spacing-md);
}

.trend-title {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
}

.title-icon {
  font-size: 24px;
  color: var(--color-primary);
}

.title-text {
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-primary);
}

.trend-controls {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
  flex-wrap: wrap;
}

.resident-select {
  min-width: 200px;
}

.resident-option {
  display: flex;
  align-items: center;
  gap: var(--spacing-xs);
}

.resident-phone {
  margin-left: auto;
  color: var(--color-text-secondary);
  font-size: var(--font-size-sm);
}

.range-selector :deep(.el-radio-button__inner) {
  border-radius: var(--radius-md);
  padding: 8px 16px;
  transition: all var(--transition-fast);
}

.chart-container {
  height: 400px;
  padding: var(--spacing-md);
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

.filter-wrapper {
  flex: 1;
  max-width: 300px;
  min-width: 200px;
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

.health-table {
  border-radius: var(--radius-lg);
}

.health-table :deep(.el-table__header th) {
  background: var(--color-gray-50);
  color: var(--color-text-primary);
  font-weight: var(--font-weight-semibold);
  border-bottom: 2px solid var(--color-border);
}

.health-table :deep(.el-table__body tr:hover > td) {
  background: var(--color-surface-hover) !important;
}

.resident-cell {
  display: flex;
  align-items: center;
  gap: var(--spacing-xs);
}

.resident-icon {
  color: var(--color-primary);
}

.bp-value {
  display: flex;
  align-items: center;
  gap: 4px;
  font-weight: var(--font-weight-medium);
}

.bp-value .separator {
  color: var(--color-text-secondary);
}

.text-danger {
  color: var(--color-error);
  font-weight: var(--font-weight-bold);
}

.text-warning {
  color: var(--color-warning);
  font-weight: var(--font-weight-bold);
}

.action-buttons {
  display: flex;
  gap: var(--spacing-xs);
  justify-content: center;
}

/* 分页 */
.pagination-wrapper {
  display: flex;
  justify-content: center;
  padding: var(--spacing-lg);
  border-top: 1px solid var(--color-border-light);
}

/* 对话框 */
.health-dialog :deep(.el-dialog),
.import-dialog :deep(.el-dialog) {
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-xl);
}

.health-dialog :deep(.el-dialog__header),
.import-dialog :deep(.el-dialog__header) {
  padding: var(--spacing-xl);
  border-bottom: 1px solid var(--color-border);
}

.health-dialog :deep(.el-dialog__body),
.import-dialog :deep(.el-dialog__body) {
  padding: var(--spacing-xl);
}

.health-form :deep(.el-form-item) {
  margin-bottom: var(--spacing-lg);
}

.health-form :deep(.el-input__wrapper),
.health-form :deep(.el-textarea__inner) {
  border-radius: var(--radius-md);
}

.form-hint {
  font-size: var(--font-size-xs);
  color: var(--color-text-secondary);
  margin-top: 4px;
  display: flex;
  align-items: center;
  gap: 4px;
}

.dialog-footer {
  display: flex;
  gap: var(--spacing-sm);
  justify-content: flex-end;
}

/* 导入对话框 */
.import-alert {
  border-radius: var(--radius-md);
  margin-bottom: var(--spacing-lg);
}

.import-alert :deep(.el-alert__content) {
  padding: var(--spacing-sm) 0;
}

.import-alert .alert-content p {
  margin: 4px 0;
  line-height: 1.8;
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
  padding: var(--spacing-xl);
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
  margin-bottom: var(--spacing-sm);
}

.upload-text em {
  color: var(--color-primary);
  font-style: normal;
  font-weight: var(--font-weight-medium);
}

.upload-tip {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  text-align: center;
  margin-top: var(--spacing-sm);
}

/* 响应式 */
@media (max-width: 768px) {
  .health-checks-container {
    padding: var(--spacing-md);
  }

  .page-title {
    font-size: var(--font-size-2xl);
  }

  .trend-header {
    flex-direction: column;
    align-items: stretch;
  }

  .trend-controls {
    flex-direction: column;
  }

  .resident-select {
    width: 100%;
  }

  .operation-bar {
    flex-direction: column;
    align-items: stretch;
  }

  .operation-buttons {
    flex-direction: column;
  }

  .filter-wrapper {
    max-width: 100%;
  }

  .chart-container {
    height: 300px;
  }
}

/* 动画 */
.trend-card,
.operation-card,
.table-card {
  animation: health-fade-in 0.3s ease-out;
}
</style>
