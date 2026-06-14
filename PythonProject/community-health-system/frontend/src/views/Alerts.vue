<template>
  <div class="alerts-page">
    <h2>健康指标状况提醒</h2>

    <!-- 个性化欢迎信息 -->
    <el-alert
      :title="welcomeMessage"
      :type="currentUserRole === 'resident' ? 'warning' : 'info'"
      :closable="false"
      style="margin-bottom: 20px;"
    >
      <template #default>
        <div v-if="currentUserRole === 'resident'">
          您有 <strong>{{ abnormalCount }}</strong> 项健康指标异常，请注意关注
        </div>
        <div v-else-if="currentUserRole === 'doctor'">
          您负责的居民中有 <strong>{{ abnormalCount }}</strong> 项健康异常需要关注
        </div>
        <div v-else>
          系统监测到 <strong>{{ abnormalCount }}</strong> 项健康指标异常
        </div>
      </template>
    </el-alert>

    <!-- 统计卡片 -->
    <el-row :gutter="20" style="margin-bottom: 20px;">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card stat-danger">
          <el-statistic title="高血压预警" :value="stats.highBP">
            <template #prefix>
              <el-icon color="#F56C6C"><Warning /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card stat-warning">
          <el-statistic title="血糖异常" :value="stats.abnormalBS">
            <template #prefix>
              <el-icon color="#E6A23C"><Warning /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card stat-info">
          <el-statistic title="体温异常" :value="stats.abnormalTemp">
            <template #prefix>
              <el-icon color="#409EFF"><Warning /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card stat-success">
          <el-statistic title="正常检测" :value="stats.normal">
            <template #prefix>
              <el-icon color="#67C23A"><CircleCheck /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>
    </el-row>

    <!-- 日常健康建议 -->
    <el-card style="margin-bottom: 20px;" v-if="currentUserRole === 'resident'">
      <template #header>
        <div style="display: flex; align-items: center;">
          <el-icon color="#409EFF" style="margin-right: 5px;"><InfoFilled /></el-icon>
          <span style="font-weight: bold;">今日健康建议</span>
        </div>
      </template>
      <el-timeline>
        <el-timeline-item
          v-for="(tip, index) in dailyTips"
          :key="index"
          :icon="tip.icon"
          :type="tip.type"
          :color="tip.color"
        >
          <div class="tip-content">
            <h4>{{ tip.title }}</h4>
            <p>{{ tip.content }}</p>
          </div>
        </el-timeline-item>
      </el-timeline>
    </el-card>

    <!-- 筛选栏 -->
    <div style="margin-bottom: 20px; display: flex; gap: 10px; align-items: center;">
      <el-select v-model="filterType" placeholder="按类型筛选" style="width: 150px;" clearable @change="handleFilter">
        <el-option label="全部" :value="null" />
        <el-option label="血压异常" value="blood_pressure" />
        <el-option label="血糖异常" value="blood_sugar" />
        <el-option label="体温异常" value="temperature" />
      </el-select>
      <el-select v-model="filterLevel" placeholder="按级别筛选" style="width: 150px;" clearable @change="handleFilter">
        <el-option label="全部" :value="null" />
        <el-option label="严重" value="severe" />
        <el-option label="中等" value="medium" />
        <el-option label="轻微" value="mild" />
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

    <!-- 异常指标列表 -->
    <el-table :data="tableData" border>
      <el-table-column prop="check_id" label="检测ID" width="100" />
      <el-table-column prop="resident_name" label="居民姓名" width="120" v-if="currentUserRole !== 'resident'" />
      <el-table-column prop="check_date" label="检测时间" width="170" />
      <el-table-column label="血压 (mmHg)" width="140">
        <template #default="scope">
          <span :class="getBPClass(scope.row)">
            {{ scope.row.blood_pressure_systolic }}/{{ scope.row.blood_pressure_diastolic }}
          </span>
        </template>
      </el-table-column>
      <el-table-column label="血糖 (mmol/L)" width="120">
        <template #default="scope">
          <span :class="getBSClass(scope.row)">
            {{ scope.row.blood_sugar }}
          </span>
        </template>
      </el-table-column>
      <el-table-column label="体温 (℃)" width="100">
        <template #default="scope">
          <span :class="getTempClass(scope.row)">
            {{ scope.row.temperature }}
          </span>
        </template>
      </el-table-column>
      <el-table-column label="异常提醒" min-width="250">
        <template #default="scope">
          <div v-for="(alert, index) in scope.row.alerts" :key="index" class="alert-item">
            <el-tag :type="getAlertType(alert)" size="small" style="margin-right: 5px;">
              {{ getAlertLevel(alert) }}
            </el-tag>
            <span>{{ alert }}</span>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="scope">
          <el-button size="small" type="primary" @click="showAdvice(scope.row)" icon="ChatDotRound">
            健康建议
          </el-button>
          <el-button
            size="small"
            type="warning"
            @click="contactDoctor(scope.row)"
            icon="Phone"
            v-if="currentUserRole === 'resident'"
          >
            联系医生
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

    <!-- 健康建议对话框 -->
    <el-dialog v-model="adviceVisible" title="健康建议" width="600px">
      <div v-if="currentAdvice">
        <el-descriptions :column="2" border style="margin-bottom: 20px;">
          <el-descriptions-item label="检测时间">{{ currentAdvice.check_date }}</el-descriptions-item>
          <el-descriptions-item label="居民姓名">{{ currentAdvice.resident_name }}</el-descriptions-item>
          <el-descriptions-item label="血压">
            {{ currentAdvice.blood_pressure_systolic }}/{{ currentAdvice.blood_pressure_diastolic }} mmHg
          </el-descriptions-item>
          <el-descriptions-item label="血糖">{{ currentAdvice.blood_sugar }} mmol/L</el-descriptions-item>
          <el-descriptions-item label="体温">{{ currentAdvice.temperature }} ℃</el-descriptions-item>
        </el-descriptions>

        <el-card shadow="never" style="margin-top: 20px;" v-for="(advice, index) in generatedAdvice" :key="index">
          <template #header>
            <div style="display: flex; align-items: center;">
              <el-icon :color="advice.color" style="margin-right: 5px;">
                <component :is="advice.icon" />
              </el-icon>
              <span style="font-weight: bold;">{{ advice.title }}</span>
            </div>
          </template>
          <div class="advice-content">
            <p v-for="(item, i) in advice.items" :key="i">
              {{ i + 1 }}. {{ item }}
            </p>
          </div>
        </el-card>
      </div>
      <template #footer>
        <el-button @click="adviceVisible = false">关闭</el-button>
        <el-button type="primary" @click="printAdvice" icon="Printer">打印建议</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { alertApi } from '../api'
import { Warning, CircleCheck, InfoFilled } from '@element-plus/icons-vue'

const tableData = ref([])
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)
const filterType = ref(null)
const filterLevel = ref(null)
const dateRange = ref(null)
const adviceVisible = ref(false)
const currentAdvice = ref(null)
const generatedAdvice = ref([])

const currentUserRole = ref('')
const currentUserId = ref(null)
const abnormalCount = ref(0)

const stats = ref({
  highBP: 0,
  abnormalBS: 0,
  abnormalTemp: 0,
  normal: 0
})

const dailyTips = ref([
  {
    title: '饮食建议',
    content: '今日宜清淡饮食，多吃新鲜蔬菜水果，控制盐分摄入',
    icon: 'Apple',
    type: 'success',
    color: '#67C23A'
  },
  {
    title: '运动提醒',
    content: '建议进行30分钟的有氧运动，如散步、慢跑等',
    icon: 'WalkMan',
    type: 'primary',
    color: '#409EFF'
  },
  {
    title: '定期检测',
    content: '请按时测量血压血糖，保持健康监测习惯',
    icon: 'Monitor',
    type: 'warning',
    color: '#E6A23C'
  },
  {
    title: '充足休息',
    content: '保证每天7-8小时睡眠，避免熬夜',
    icon: 'MostlyCloudy',
    type: 'info',
    color: '#909399'
  }
])

const welcomeMessage = computed(() => {
  if (currentUserRole.value === 'resident') {
    return '您的健康指标监测'
  } else if (currentUserRole.value === 'doctor') {
    return '居民健康指标监测'
  }
  return '健康指标状况提醒'
})

onMounted(async () => {
  const userStr = localStorage.getItem('user')
  if (userStr) {
    const user = JSON.parse(userStr)
    currentUserRole.value = user.role
    currentUserId.value = user.user_id
  }

  loadData()
  loadStats()
})

const loadData = async () => {
  try {
    const params = {
      page: currentPage.value,
      per_page: pageSize.value
    }

    // 如果是居民，只显示自己的异常
    if (currentUserRole.value === 'resident') {
      params.resident_id = currentUserId.value
    }

    const res = await alertApi.getList(params)
    tableData.value = res.data.data
    total.value = res.data.total
    abnormalCount.value = res.data.total
  } catch (error) {
    ElMessage.error('加载数据失败')
  }
}

const loadStats = async () => {
  try {
    const res = await alertApi.getList({ per_page: 1000 })
    const allData = res.data.data

    // 统计各类异常
    stats.value.highBP = allData.filter(item =>
      item.alerts.some(alert => alert.includes('血压'))
    ).length

    stats.value.abnormalBS = allData.filter(item =>
      item.alerts.some(alert => alert.includes('血糖'))
    ).length

    stats.value.abnormalTemp = allData.filter(item =>
      item.alerts.some(alert => alert.includes('体温'))
    ).length

    stats.value.normal = allData.filter(item =>
      item.alerts.length === 0
    ).length
  } catch (error) {
    console.error('加载统计数据失败', error)
  }
}

const handleFilter = () => {
  currentPage.value = 1
  loadData()
}

const handlePageChange = (page) => {
  currentPage.value = page
  loadData()
}

const getBPClass = (row) => {
  if (row.blood_pressure_systolic >= 140 || row.blood_pressure_diastolic >= 90) {
    return 'text-danger'
  }
  return ''
}

const getBSClass = (row) => {
  if (row.blood_sugar < 3.9 || row.blood_sugar > 6.1) {
    return 'text-warning'
  }
  return ''
}

const getTempClass = (row) => {
  if (row.temperature < 36.0 || row.temperature > 37.3) {
    return 'text-warning'
  }
  return ''
}

const getAlertType = (alert) => {
  if (alert.includes('严重') || alert.includes('过高') || alert.includes('危险')) {
    return 'danger'
  }
  if (alert.includes('偏高') || alert.includes('偏低')) {
    return 'warning'
  }
  return 'info'
}

const getAlertLevel = (alert) => {
  if (alert.includes('严重') || alert.includes('危险')) {
    return '严重'
  }
  if (alert.includes('偏高') || alert.includes('偏低')) {
    return '中等'
  }
  return '轻微'
}

const showAdvice = (row) => {
  currentAdvice.value = row
  generateAdvice(row)
  adviceVisible.value = true
}

const generateAdvice = (row) => {
  const advice = []

  // 血压建议
  if (row.blood_pressure_systolic >= 140 || row.blood_pressure_diastolic >= 90) {
    advice.push({
      title: '血压控制建议',
      icon: 'Warning',
      color: '#F56C6C',
      items: [
        '立即减少盐分摄入，每日食盐不超过6克',
        '避免高脂肪、高胆固醇食物',
        '每天进行30分钟的有氧运动',
        '保持情绪稳定，避免过度紧张',
        '建议尽快就医，必要时服用降压药物'
      ]
    })
  }

  // 血糖建议
  if (row.blood_sugar < 3.9 || row.blood_sugar > 6.1) {
    if (row.blood_sugar < 3.9) {
      advice.push({
        title: '低血糖应对措施',
        icon: 'Warning',
        color: '#E6A23C',
        items: [
          '立即补充糖分，可喝糖水或吃糖果',
          '15分钟后复测血糖',
          '避免空腹时间过长',
          '随身携带糖果以备不时之需',
          '如症状严重请立即就医'
        ]
      })
    } else {
      advice.push({
        title: '血糖控制建议',
        icon: 'Warning',
        color: '#E6A23C',
        items: [
          '控制碳水化合物摄入，少吃甜食',
          '增加膳食纤维摄入，多吃蔬菜',
          '规律进餐，避免暴饮暴食',
          '适当运动，帮助降低血糖',
          '定期监测血糖，必要时就医'
        ]
      })
    }
  }

  // 体温建议
  if (row.temperature < 36.0 || row.temperature > 37.3) {
    if (row.temperature > 37.3) {
      advice.push({
        title: '发热处理建议',
        icon: 'Warning',
        color: '#409EFF',
        items: [
          '多喝温开水，保持充足水分',
          '适当休息，避免劳累',
          '物理降温，用温水擦拭身体',
          '如体温超过38.5℃，可服用退烧药',
          '持续发热或伴有其他症状请及时就医'
        ]
      })
    } else {
      advice.push({
        title: '体温偏低处理建议',
        icon: 'InfoFilled',
        color: '#409EFF',
        items: [
          '注意保暖，增添衣物',
          '适当运动，促进血液循环',
          '喝热饮，如姜茶、热牛奶',
          '确保室内温度适宜',
          '如持续低温请咨询医生'
        ]
      })
    }
  }

  // 通用建议
  advice.push({
    title: '日常健康管理',
    icon: 'CircleCheck',
    color: '#67C23A',
    items: [
      '保持规律的作息时间',
      '均衡饮食，营养搭配',
      '适量运动，增强体质',
      '定期体检，及时发现问题',
      '保持良好心态，减轻压力'
    ]
  })

  generatedAdvice.value = advice
}

const contactDoctor = (row) => {
  ElMessage.info('正在为您转接医生咨询...')
  // 跳转到在线咨询页面
  setTimeout(() => {
    window.location.href = '/#/consultations'
  }, 1000)
}

const printAdvice = () => {
  window.print()
  ElMessage.success('正在准备打印...')
}
</script>

<style scoped>
.alerts-page {
  padding: 20px;
}

.stat-card {
  cursor: pointer;
  transition: transform 0.2s;
}

.stat-card:hover {
  transform: translateY(-5px);
}

.text-danger {
  color: #F56C6C;
  font-weight: bold;
}

.text-warning {
  color: #E6A23C;
  font-weight: bold;
}

.alert-item {
  margin: 5px 0;
  display: flex;
  align-items: center;
}

.tip-content h4 {
  margin: 0 0 8px 0;
  color: #303133;
}

.tip-content p {
  margin: 0;
  color: #606266;
  line-height: 1.6;
}

.advice-content p {
  margin: 8px 0;
  line-height: 1.8;
  color: #606266;
}

@media print {
  .el-button,
  .el-pagination {
    display: none;
  }
}
</style>
