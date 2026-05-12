<template>
  <div class="diseases">
    <div class="page-header">
      <h1 class="page-title">棉花病害知识图谱</h1>
      <p class="page-subtitle">可视化探索五种常见棉花病害的症状特征和防治方法</p>
    </div>
    
    <el-row :gutter="24" class="chat-section">
      <el-col :span="24">
        <el-card shadow="hover" class="chat-card">
          <template #header>
            <div class="card-header">
              <el-icon class="header-icon"><ChatDotRound /></el-icon>
              <span class="header-title">智能问答助手</span>
              <el-tag size="small" type="info">关于棉花病害的问题都可以问我</el-tag>
            </div>
          </template>

          <div class="chat-container">
            <div class="chat-messages" ref="chatMessagesRef">
              <div v-if="chatHistory.length === 0" class="chat-welcome">
                <el-icon :size="48" color="#3a7bd5"><ChatLineSquare /></el-icon>
                <h3>欢迎使用智能问答助手</h3>
                <p>您可以询问任何关于棉花病害的问题，例如：</p>
                <div class="quick-questions">
                  <el-button size="small" @click="askQuickQuestion('枯萎病有什么症状？')">枯萎病有什么症状？</el-button>
                  <el-button size="small" @click="askQuickQuestion('如何防治卷叶病？')">如何防治卷叶病？</el-button>
                  <el-button size="small" @click="askQuickQuestion('灰霉病和叶斑病有什么区别？')">灰霉病和叶斑病有什么区别？</el-button>
                </div>
              </div>

              <div v-for="(msg, index) in chatHistory" :key="index" :class="['message', msg.role]">
                <div class="message-avatar">
                  <el-icon v-if="msg.role === 'user'" :size="24"><User /></el-icon>
                  <el-icon v-else :size="24" color="#3a7bd5"><Service /></el-icon>
                </div>
                <div class="message-content">
                  <!-- 助手消息且正在加载时显示思考中 -->
                  <div v-if="msg.role === 'assistant' && chatLoading && index === chatHistory.length - 1" class="thinking-indicator">
                    <el-icon class="is-loading"><Loading /></el-icon>
                    <span>思考中...</span>
                  </div>
                  <div class="message-text">{{ msg.content }}</div>
                  <div class="message-footer">
                    <span v-if="msg.responseTime" class="response-time-tag">
                      <el-icon><Timer /></el-icon>
                      {{ msg.responseTime }}s
                    </span>
                    <span class="message-time">{{ msg.time }}</span>
                  </div>
                </div>
              </div>
            </div>

            <div class="chat-input-area">
              <el-input
                v-model="chatInput"
                type="textarea"
                :rows="2"
                placeholder="输入您的问题... (Enter 发送，Shift+Enter 换行)"
                @keydown="handleChatKeydown"
                :disabled="chatLoading"
                resize="none"
              />
              <el-button 
                type="primary" 
                @click="sendMessage" 
                :loading="chatLoading"
                :disabled="!chatInput.trim()"
                class="send-btn"
              >
                <el-icon><Promotion /></el-icon>
                发送
              </el-button>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="24" class="graph-section">
      <el-col :span="24">
        <el-card shadow="hover" class="graph-card">
          <template #header>
            <div class="card-header">
              <el-icon class="header-icon"><Connection /></el-icon>
              <span class="header-title">知识图谱可视化</span>
              <el-space>
                <el-tag size="small" type="success">🌿 棉花</el-tag>
                <el-tag size="small" type="danger">🍂 病害</el-tag>
                <el-tag size="small" type="warning">⚡ 症状</el-tag>
                <el-tag size="small" type="primary">💊 防治</el-tag>
                <el-button size="small" @click="refreshGraph" :loading="graphLoading">
                  <el-icon><Refresh /></el-icon>
                  刷新
                </el-button>
              </el-space>
            </div>
          </template>

          <el-skeleton v-if="graphLoading" :rows="10" animated />
          
          <div v-else class="graph-container">
            <div ref="graphRef" class="echarts-graph"></div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-dialog
      v-model="dialogVisible"
      :title="selectedNode?.name"
      width="600px"
    >
      <div v-if="selectedNode" class="node-detail">
        <div class="node-icon" v-if="selectedNode.icon">{{ selectedNode.icon }}</div>
        <el-descriptions :column="1" border>
          <el-descriptions-item label="名称">{{ selectedNode.name }}</el-descriptions-item>
          <el-descriptions-item label="类型">{{ getNodeCategoryName(selectedNode.category) }}</el-descriptions-item>
          <el-descriptions-item label="描述">{{ selectedNode.description }}</el-descriptions-item>
        </el-descriptions>

        <div v-if="selectedNode.category === 'disease'" class="disease-actions">
          <el-divider />
          <el-button type="primary" @click="goToDetect">
            <el-icon><Upload /></el-icon>
            去识别此病害
          </el-button>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ChatDotRound, ChatLineSquare, User, Service, Loading, Timer } from '@element-plus/icons-vue'
import { getKnowledgeGraph, chatWithLLM, chatWithLLMStreamPost } from '@/api'
import * as echarts from 'echarts'

const router = useRouter()
const graphRef = ref(null)
const chatMessagesRef = ref(null)
const graphLoading = ref(true)
const chatLoading = ref(false)
const dialogVisible = ref(false)
const selectedNode = ref(null)
const chatInput = ref('')
const chatHistory = ref([])
let graphInstance = null

const categoryColors = {
  'center': '#67c23a',
  'disease': '#f56c6c',
  'symptom': '#e6a23c',
  'treatment': '#409eff',
  'treatment_detail': '#909399'
}

const categoryNames = {
  'center': '中心节点',
  'disease': '病害',
  'symptom': '症状',
  'treatment': '防治方法',
  'treatment_detail': '防治措施'
}

const getNodeCategoryName = (category) => {
  return categoryNames[category] || category
}

const fetchKnowledgeGraph = async () => {
  graphLoading.value = true
  try {
    const response = await getKnowledgeGraph()
    console.log('Knowledge graph response:', response)
    const graphData = response.success ? response.data : response
    console.log('Graph data:', graphData)
    if (!graphData || !graphData.nodes) {
      ElMessage.error('知识图谱数据格式错误')
      return
    }
    // 先设置 loading 为 false，让 DOM 渲染
    graphLoading.value = false
    // 等待 DOM 更新完成后再渲染图表
    await nextTick()
    // 再等待一帧确保 DOM 完全渲染
    await new Promise(resolve => setTimeout(resolve, 100))
    renderGraph(graphData)
  } catch (error) {
    console.error('Error fetching knowledge graph:', error)
    ElMessage.error('获取知识图谱失败：' + (error.response?.data?.detail || error.message))
    graphLoading.value = false
  }
}

const renderGraph = (graphData) => {
  console.log('renderGraph called, graphRef.value:', graphRef.value)
  if (!graphRef.value) {
    console.error('graphRef.value is null, cannot render graph')
    return
  }

  if (graphInstance) {
    graphInstance.dispose()
  }

  graphInstance = echarts.init(graphRef.value)

  const nodes = graphData.nodes.map(node => ({
    id: node.id,
    name: node.name,
    category: node.category,
    symbolSize: getNodeSize(node.category),
    label: {
      show: true,
      fontSize: 12,
      fontWeight: 'bold'
    },
    itemStyle: {
      color: categoryColors[node.category] || '#409eff'
    },
    ...node
  }))

  const links = graphData.links.map(link => ({
    source: link.source,
    target: link.target,
    name: link.name,
    lineStyle: {
      width: getLinkWidth(link.value),
      curveness: 0.2
    },
    label: {
      show: true,
      fontSize: 10
    }
  }))

  // 定义 categories 用于图例和颜色
  const categories = [
    { name: 'center', itemStyle: { color: '#67c23a' } },
    { name: 'disease', itemStyle: { color: '#f56c6c' } },
    { name: 'symptom', itemStyle: { color: '#e6a23c' } },
    { name: 'treatment', itemStyle: { color: '#409eff' } },
    { name: 'treatment_detail', itemStyle: { color: '#909399' } }
  ]

  const option = {
    tooltip: {
      trigger: 'item',
      formatter: function(params) {
        if (params.dataType === 'node') {
          return `<div style="max-width: 300px; word-wrap: break-word; white-space: normal;">
            <h4 style="margin: 0 0 8px 0;">${params.data.icon || ''} ${params.data.name}</h4>
            <p style="margin: 0; font-size: 12px; line-height: 1.5; word-wrap: break-word; white-space: normal;">${params.data.description || ''}</p>
          </div>`
        }
        return `${params.data.name}`
      }
    },
    legend: {
      show: false
    },
    series: [
      {
        type: 'graph',
        layout: 'force',
        data: nodes,
        links: links,
        categories: categories,
        roam: true,
        draggable: true,
        force: {
          repulsion: 800,
          gravity: 0.1,
          edgeLength: [100, 200],
          layoutAnimation: true
        },
        emphasis: {
          focus: 'adjacency',
          lineStyle: {
            width: 4
          }
        },
        lineStyle: {
          color: 'source',
          curveness: 0.2
        }
      }
    ]
  }

  console.log('Setting ECharts option with nodes:', nodes.length, 'links:', links.length)
  try {
    graphInstance.setOption(option)
    console.log('ECharts option set successfully')
    // 强制刷新图表
    graphInstance.resize()
  } catch (e) {
    console.error('Error setting ECharts option:', e)
  }

  graphInstance.on('click', function(params) {
    if (params.dataType === 'node') {
      selectedNode.value = params.data
      dialogVisible.value = true
    }
  })

  window.addEventListener('resize', () => {
    graphInstance?.resize()
  })
}

const getNodeSize = (category) => {
  const sizes = {
    'center': 80,
    'disease': 60,
    'symptom': 40,
    'treatment': 50,
    'treatment_detail': 35
  }
  return sizes[category] || 40
}

const getLinkWidth = (value) => {
  const widths = {
    1: 3,
    2: 2,
    3: 2,
    4: 1.5
  }
  return widths[value] || 2
}

const refreshGraph = () => {
  fetchKnowledgeGraph()
}

const sendMessage = async () => {
  const message = chatInput.value.trim()
  if (!message || chatLoading.value) return

  const now = new Date()
  const timeStr = `${now.getHours().toString().padStart(2, '0')}:${now.getMinutes().toString().padStart(2, '0')}`

  chatHistory.value.push({
    role: 'user',
    content: message,
    time: timeStr
  })

  chatInput.value = ''
  chatLoading.value = true

  await nextTick()
  scrollToBottom()

  try {
    const history = chatHistory.value.map(msg => ({
      role: msg.role,
      content: msg.content
    }))

    // 创建助手消息占位
    const replyTime = new Date()
    const replyTimeStr = `${replyTime.getHours().toString().padStart(2, '0')}:${replyTime.getMinutes().toString().padStart(2, '0')}`
    
    const assistantMessage = {
      role: 'assistant',
      content: '',
      time: replyTimeStr
    }
    chatHistory.value.push(assistantMessage)

    // 使用流式接口
    const result = await chatWithLLMStreamPost(message, history, (chunk, fullContent) => {
      // 逐字更新内容
      assistantMessage.content = fullContent
      // 触发响应式更新
      chatHistory.value = [...chatHistory.value]
      scrollToBottom()
    })
    
    // 添加响应时间
    if (result && result.responseTime) {
      assistantMessage.responseTime = result.responseTime
      chatHistory.value = [...chatHistory.value]
    }
  } catch (error) {
    console.error('Chat error:', error)
    const errorTime = new Date()
    const errorTimeStr = `${errorTime.getHours().toString().padStart(2, '0')}:${errorTime.getMinutes().toString().padStart(2, '0')}`

    chatHistory.value.push({
      role: 'assistant',
      content: '抱歉，请求失败。请检查网络连接或稍后重试。',
      time: errorTimeStr
    })
  } finally {
    chatLoading.value = false
    await nextTick()
    scrollToBottom()
  }
}

const handleChatKeydown = (e) => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    sendMessage()
  }
}

const askQuickQuestion = (question) => {
  chatInput.value = question
  sendMessage()
}

const scrollToBottom = () => {
  if (chatMessagesRef.value) {
    chatMessagesRef.value.scrollTop = chatMessagesRef.value.scrollHeight
  }
}

const goToDetect = () => {
  dialogVisible.value = false
  router.push('/detect')
}

onMounted(() => {
  fetchKnowledgeGraph()
})
</script>

<style scoped>
.diseases {
  padding: 0;
}

.page-header {
  text-align: center;
  padding: 20px 20px;
  background: linear-gradient(135deg, #2c5aa0 0%, #3a7bd5 100%);
  color: white;
  margin-bottom: 20px;
}

.page-title {
  font-size: 28px;
  margin-bottom: 8px;
  font-weight: 700;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
}

.page-subtitle {
  font-size: 14px;
  opacity: 0.9;
  font-weight: 400;
}

.chat-section {
  margin-bottom: 24px;
}

.chat-card,
.graph-card {
  border-radius: 12px;
  border: 1px solid #e8e8e8;
  transition: none;
  width: 100%;
}

.chat-card:hover,
.graph-card:hover {
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1) !important;
  transform: none;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 18px;
  font-weight: 600;
  color: #2c3e50;
}

.header-icon {
  font-size: 20px;
  color: #3a7bd5;
}

.header-title {
  font-weight: 600;
}

.chat-container {
  display: flex;
  flex-direction: column;
  height: 600px;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
  margin-bottom: 16px;
}

.chat-welcome {
  text-align: center;
  padding: 60px 20px;
  color: #5a6c7d;
}

.chat-welcome h3 {
  margin: 16px 0 8px 0;
  color: #2c3e50;
  font-size: 20px;
}

.chat-welcome p {
  margin: 8px 0 16px 0;
  font-size: 14px;
}

.quick-questions {
  display: flex;
  gap: 12px;
  justify-content: center;
  flex-wrap: wrap;
  margin-top: 16px;
}

.message {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
  animation: fadeIn 0.3s ease;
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

.message.user {
  flex-direction: row-reverse;
}

.message-avatar {
  flex-shrink: 0;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: #e8e8e8;
  display: flex;
  align-items: center;
  justify-content: center;
}

.message.user .message-avatar {
  background: #3a7bd5;
  color: white;
}

.message-content {
  max-width: 70%;
  background: white;
  padding: 12px 16px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.message.user .message-content {
  background: #3a7bd5;
  color: white;
}

.message-text {
  line-height: 1.6;
  word-wrap: break-word;
}

.message-time {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
  text-align: right;
}

.message.user .message-time {
  color: rgba(255, 255, 255, 0.7);
}

.message-footer {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 4px;
}

.response-time-tag {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 2px 8px;
  background: rgba(102, 126, 234, 0.1);
  color: #667eea;
  border-radius: 12px;
  font-size: 11px;
  font-weight: 500;
}

.response-time-tag .el-icon {
  font-size: 12px;
}

.thinking-indicator {
  font-size: 12px;
  color: #909399;
  margin-bottom: 8px;
  display: flex;
  align-items: center;
  gap: 6px;
}

.chat-input-area {
  display: flex;
  gap: 12px;
  align-items: flex-end;
}

.chat-input-area :deep(.el-textarea) {
  flex: 1;
}

.send-btn {
  height: 40px;
  padding: 0 24px;
}

.graph-section {
  margin-bottom: 24px;
}

.graph-container {
  height: 700px;
  width: 100%;
}

.echarts-graph {
  width: 100%;
  height: 100%;
}

.node-detail {
  padding: 0 8px;
}

.node-icon {
  text-align: center;
  font-size: 64px;
  margin-bottom: 16px;
}

.disease-actions {
  text-align: center;
  margin-top: 16px;
}

@media (max-width: 768px) {
  .page-title {
    font-size: 28px;
  }
  
  .page-subtitle {
    font-size: 16px;
  }
  
  .chat-container {
    height: 500px;
  }
  
  .graph-container {
    height: 500px;
  }
  
  .message-content {
    max-width: 85%;
  }
  
  .quick-questions {
    flex-direction: column;
  }
}
</style>
