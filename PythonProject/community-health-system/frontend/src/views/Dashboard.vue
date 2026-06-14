<template>
  <div>
    <h2>系统首页</h2>
    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>居民总数</span>
            </div>
          </template>
          <div class="card-value">{{ overview.total_residents || 0 }}</div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>健康检测次数</span>
            </div>
          </template>
          <div class="card-value">{{ overview.total_health_checks || 0 }}</div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>预约总数</span>
            </div>
          </template>
          <div class="card-value">{{ overview.total_appointments || 0 }}</div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>年龄分布统计</span>
            </div>
          </template>
          <div ref="ageChartRef" style="height: 300px;"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>异常指标统计</span>
            </div>
          </template>
          <div ref="abnormalChartRef" style="height: 300px;"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import * as echarts from 'echarts'
import { statisticsApi } from '../api'

const overview = ref({})
const ageChartRef = ref(null)
const abnormalChartRef = ref(null)

const loadOverview = async () => {
  const res = await statisticsApi.getOverview()
  overview.value = res.data.data
}

const loadAgeChart = async () => {
  const res = await statisticsApi.getAgeDistribution()
  const data = res.data.data
  
  const chart = echarts.init(ageChartRef.value)
  chart.setOption({
    tooltip: { trigger: 'item' },
    series: [{
      type: 'pie',
      radius: '50%',
      data: Object.entries(data).map(([name, value]) => ({ name, value })),
      emphasis: {
        itemStyle: {
          shadowBlur: 10,
          shadowOffsetX: 0,
          shadowColor: 'rgba(0, 0, 0, 0.5)'
        }
      }
    }]
  })
}

const loadAbnormalChart = async () => {
  const res = await statisticsApi.getAbnormalCount()
  const data = res.data.data
  
  const chart = echarts.init(abnormalChartRef.value)
  chart.setOption({
    tooltip: { trigger: 'axis' },
    xAxis: {
      type: 'category',
      data: ['血压异常', '血糖异常', '体温异常']
    },
    yAxis: {
      type: 'value'
    },
    series: [{
      data: [data.abnormal_blood_pressure, data.abnormal_blood_sugar, data.abnormal_temperature],
      type: 'bar',
      itemStyle: { color: '#F56C6C' }
    }]
  })
}

onMounted(() => {
  loadOverview()
  loadAgeChart()
  loadAbnormalChart()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.card-value {
  font-size: 36px;
  font-weight: bold;
  text-align: center;
  color: #409EFF;
}
</style>
