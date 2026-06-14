<template>
  <div>
    <h2>健康数据统计分析</h2>
    
    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>年龄分布统计</span>
            </div>
          </template>
          <div ref="ageChartRef" style="height: 350px;"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>异常指标人数统计</span>
            </div>
          </template>
          <div ref="abnormalChartRef" style="height: 350px;"></div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="24">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>健康指标平均值</span>
            </div>
          </template>
          <el-table :data="indicatorData" border style="width: 100%">
            <el-table-column prop="name" label="指标名称" />
            <el-table-column prop="value" label="平均值" />
            <el-table-column prop="normal_range" label="正常范围" />
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import * as echarts from 'echarts'
import { statisticsApi } from '../api'

const ageChartRef = ref(null)
const abnormalChartRef = ref(null)
const indicatorData = ref([])

const loadAgeChart = async () => {
  const res = await statisticsApi.getAgeDistribution()
  const data = res.data.data
  
  const chart = echarts.init(ageChartRef.value)
  chart.setOption({
    tooltip: { trigger: 'item' },
    legend: { orient: 'vertical', left: 'left' },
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
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    legend: { data: ['异常人数'] },
    xAxis: { type: 'category', data: ['血压异常', '血糖异常', '体温异常'] },
    yAxis: { type: 'value' },
    series: [{
      name: '异常人数',
      type: 'bar',
      data: [
        { value: data.abnormal_blood_pressure, itemStyle: { color: '#F56C6C' } },
        { value: data.abnormal_blood_sugar, itemStyle: { color: '#E6A23C' } },
        { value: data.abnormal_temperature, itemStyle: { color: '#409EFF' } }
      ]
    }]
  })
}

const loadIndicatorAverages = async () => {
  const res = await statisticsApi.getIndicatorAverages()
  const data = res.data.data
  
  indicatorData.value = [
    { name: '收缩压(mmHg)', value: data.blood_pressure_systolic_avg, normal_range: '90-140' },
    { name: '舒张压(mmHg)', value: data.blood_pressure_diastolic_avg, normal_range: '60-90' },
    { name: '血糖(mmol/L)', value: data.blood_sugar_avg, normal_range: '3.9-6.1' },
    { name: '体温(°C)', value: data.temperature_avg, normal_range: '36.0-37.3' },
    { name: '心率(次/分)', value: data.heart_rate_avg, normal_range: '60-100' }
  ]
}

onMounted(() => {
  loadAgeChart()
  loadAbnormalChart()
  loadIndicatorAverages()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
