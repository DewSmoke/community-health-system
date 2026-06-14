<template>
  <div>
    <h2>基础药品常识查询</h2>
    <el-button type="primary" @click="showAddDialog" style="margin: 20px 0;">添加药品</el-button>
    <el-input v-model="search" placeholder="搜索药品名称或适应症" style="width: 300px; margin-left: 20px;" @input="handleSearch" />
    
    <el-table :data="tableData" border style="width: 100%; margin-top: 20px;">
      <el-table-column prop="medicine_id" label="ID" width="80" />
      <el-table-column prop="name" label="药品名称" width="150" />
      <el-table-column prop="category" label="分类" width="120" />
      <el-table-column prop="specification" label="规格" width="120" />
      <el-table-column prop="manufacturer" label="生产厂家" width="150" />
      <el-table-column prop="indications" label="适应症" />
      <el-table-column label="操作" width="200">
        <template #default="scope">
          <el-button size="small" @click="showDetail(scope.row)">详情</el-button>
          <el-button size="small" @click="showEditDialog(scope.row)">编辑</el-button>
          <el-button size="small" type="danger" @click="handleDelete(scope.row.medicine_id)">删除</el-button>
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
    
    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑药品' : '添加药品'">
      <el-form :model="form" label-width="100px">
        <el-form-item label="药品名称">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="分类">
          <el-input v-model="form.category" />
        </el-form-item>
        <el-form-item label="规格">
          <el-input v-model="form.specification" />
        </el-form-item>
        <el-form-item label="生产厂家">
          <el-input v-model="form.manufacturer" />
        </el-form-item>
        <el-form-item label="适应症">
          <el-input v-model="form.indications" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item label="用法用量">
          <el-input v-model="form.dosage" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item label="禁忌">
          <el-input v-model="form.contraindications" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item label="副作用">
          <el-input v-model="form.side_effects" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item label="储存方法">
          <el-input v-model="form.storage" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="detailVisible" title="药品详情">
      <el-descriptions :column="1" border>
        <el-descriptions-item label="药品名称">{{ detailData.name }}</el-descriptions-item>
        <el-descriptions-item label="分类">{{ detailData.category }}</el-descriptions-item>
        <el-descriptions-item label="规格">{{ detailData.specification }}</el-descriptions-item>
        <el-descriptions-item label="生产厂家">{{ detailData.manufacturer }}</el-descriptions-item>
        <el-descriptions-item label="适应症">{{ detailData.indications }}</el-descriptions-item>
        <el-descriptions-item label="用法用量">{{ detailData.dosage }}</el-descriptions-item>
        <el-descriptions-item label="禁忌">{{ detailData.contraindications }}</el-descriptions-item>
        <el-descriptions-item label="副作用">{{ detailData.side_effects }}</el-descriptions-item>
        <el-descriptions-item label="储存方法">{{ detailData.storage }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { medicineApi } from '../api'

const tableData = ref([])
const search = ref('')
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
const dialogVisible = ref(false)
const detailVisible = ref(false)
const isEdit = ref(false)
const editId = ref(null)
const form = ref({
  name: '',
  category: '',
  specification: '',
  manufacturer: '',
  indications: '',
  dosage: '',
  contraindications: '',
  side_effects: '',
  storage: ''
})
const detailData = ref({})

const loadData = async () => {
  const res = await medicineApi.getList({ page: currentPage.value, per_page: pageSize.value, search: search.value })
  tableData.value = res.data.data
  total.value = res.data.total
}

const handleSearch = () => {
  currentPage.value = 1
  loadData()
}

const showAddDialog = () => {
  isEdit.value = false
  form.value = { name: '', category: '', specification: '', manufacturer: '', indications: '', dosage: '', contraindications: '', side_effects: '', storage: '' }
  dialogVisible.value = true
}

const showEditDialog = (row) => {
  isEdit.value = true
  editId.value = row.medicine_id
  form.value = { ...row }
  dialogVisible.value = true
}

const showDetail = (row) => {
  detailData.value = row
  detailVisible.value = true
}

const handleSubmit = async () => {
  if (isEdit.value) {
    await medicineApi.update(editId.value, form.value)
    ElMessage.success('更新成功')
  } else {
    await medicineApi.create(form.value)
    ElMessage.success('添加成功')
  }
  dialogVisible.value = false
  loadData()
}

const handleDelete = async (id) => {
  await ElMessageBox.confirm('确定删除该药品吗？', '提示', { type: 'warning' })
  await medicineApi.delete(id)
  ElMessage.success('删除成功')
  loadData()
}

const handlePageChange = (page) => {
  currentPage.value = page
  loadData()
}

onMounted(loadData)
</script>
