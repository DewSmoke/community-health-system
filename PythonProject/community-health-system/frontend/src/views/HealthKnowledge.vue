<template>
  <div>
    <h2>健康知识发布与查看</h2>
    <div style="margin: 20px 0; display: flex; gap: 10px; flex-wrap: wrap; align-items: center;">
      <el-button type="primary" @click="showAddDialog">发布健康知识</el-button>
      <el-input v-model="search" placeholder="搜索标题或内容" style="width: 250px; margin-left: 20px;" clearable @keyup.enter="handleSearch">
        <template #append>
          <el-button @click="handleSearch">搜索</el-button>
        </template>
      </el-input>
    </div>
    
    <el-table :data="tableData" border style="width: 100%">
      <el-table-column prop="knowledge_id" label="ID" width="80" />
      <el-table-column prop="title" label="标题" />
      <el-table-column prop="category" label="分类" width="120" />
      <el-table-column prop="author_name" label="作者" width="120" />
      <el-table-column prop="views" label="浏览量" width="100" />
      <el-table-column prop="publish_date" label="发布时间" width="180" />
      <el-table-column label="操作" width="200">
        <template #default="scope">
          <el-button size="small" @click="showDetail(scope.row)">查看</el-button>
          <el-button size="small" @click="showEditDialog(scope.row)">编辑</el-button>
          <el-button size="small" type="danger" @click="handleDelete(scope.row.knowledge_id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
    
    <el-pagination
      style="margin-top: 20px;"
      @current-change="handlePageChange"
      :current-page="currentPage"
      :page-size="pageSize"
      layout="total, prev, pager, next"
      :total="total"
    />
    
    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑健康知识' : '发布健康知识'">
      <el-form :model="form" label-width="100px">
        <el-form-item label="标题">
          <el-input v-model="form.title" />
        </el-form-item>
        <el-form-item label="分类">
          <el-select v-model="form.category">
            <el-option label="慢性病防治" value="慢性病防治" />
            <el-option label="季节性健康" value="季节性健康" />
            <el-option label="健康生活方式" value="健康生活方式" />
            <el-option label="饮食营养" value="饮食营养" />
          </el-select>
        </el-form-item>
        <el-form-item label="内容">
          <el-input v-model="form.content" type="textarea" :rows="10" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="detailVisible" title="健康知识详情">
      <h3>{{ detailData.title }}</h3>
      <p style="color: #999;">分类：{{ detailData.category }} | 作者：{{ detailData.author_name }} | 浏览量：{{ detailData.views }}</p>
      <div style="margin-top: 20px; white-space: pre-wrap;">{{ detailData.content }}</div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import axios from 'axios'

const API_BASE = 'http://127.0.0.1:5000/api'

const tableData = ref([])
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
const dialogVisible = ref(false)
const detailVisible = ref(false)
const isEdit = ref(false)
const editId = ref(null)
const search = ref('')
const form = ref({ title: '', category: '慢性病防治', content: '' })
const detailData = ref({})

const loadData = async () => {
  try {
    const res = await axios.get(`${API_BASE}/health-knowledge/`, {
      params: { 
        page: currentPage.value, 
        per_page: pageSize.value,
        search: search.value
      }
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

const showAddDialog = () => {
  isEdit.value = false
  form.value = { title: '', category: '慢性病防治', content: '' }
  dialogVisible.value = true
}

const showEditDialog = (row) => {
  isEdit.value = true
  editId.value = row.knowledge_id
  form.value = { ...row }
  dialogVisible.value = true
}

const showDetail = async (row) => {
  try {
    const res = await axios.get(`${API_BASE}/health-knowledge/${row.knowledge_id}`)
    detailData.value = res.data.data
    detailVisible.value = true
  } catch (error) {
    ElMessage.error('加载详情失败')
  }
}

const handleSubmit = async () => {
  try {
    if (isEdit.value) {
      await axios.put(`${API_BASE}/health-knowledge/${editId.value}`, form.value)
      ElMessage.success('更新成功')
    } else {
      await axios.post(`${API_BASE}/health-knowledge/`, form.value)
      ElMessage.success('发布成功')
    }
    dialogVisible.value = false
    loadData()
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

const handleDelete = async (id) => {
  try {
    await ElMessageBox.confirm('确定删除该健康知识吗？', '提示', { type: 'warning' })
    await axios.delete(`${API_BASE}/health-knowledge/${id}`)
    ElMessage.success('删除成功')
    loadData()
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
