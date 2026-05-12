<template>
  <div class="home">
    <div class="hero-section">
      <div class="hero-content">
        <div class="hero-main">
          <h1 class="title">内蒙古棉田棉花病害智能识别系统</h1>
          <p class="subtitle">基于 YOLOv11 深度学习算法，快速准确识别棉花病害</p>
          <div class="stats">
            <el-statistic title="支持病害种类" :value="6" suffix="种">
              <template #prefix>
                <el-icon><Document /></el-icon>
              </template>
            </el-statistic>
            <el-statistic title="识别准确率" :value="82.9" suffix="%">
              <template #prefix>
                <el-icon><TrendCharts /></el-icon>
              </template>
            </el-statistic>
            <el-statistic title="识别速度" :value="100" suffix="毫秒/张">
              <template #prefix>
                <el-icon><Timer /></el-icon>
              </template>
            </el-statistic>
          </div>
          <div class="hero-actions">
            <el-button class="action-btn" @click="goToDetect">
              <el-icon class="action-icon"><Camera /></el-icon>
              <span class="action-text">智能识别</span>
              <span class="action-desc">YOLOv11 快速准确</span>
            </el-button>
            <el-button class="action-btn" @click="goToDiseases">
              <el-icon class="action-icon"><DataAnalysis /></el-icon>
              <span class="action-text">病害知识</span>
              <span class="action-desc">了解各类病害特征</span>
            </el-button>
          </div>
          <div class="background-label-wrapper">
            <div class="background-label">
              <el-icon><InfoFilled /></el-icon>
              <span>内蒙古棉田背景介绍</span>
            </div>
          </div>
        </div>
        <div class="hero-middle">
          <div class="dataset-info">
            <h3>数据集详情</h3>
            <div class="dataset-stats">
              <div class="dataset-stat">
                <span class="stat-label">总张数</span>
                <span class="stat-value">2319张</span>
              </div>
              <div class="dataset-stat">
                <span class="stat-label">训练集</span>
                <span class="stat-value">1854张</span>
              </div>
              <div class="dataset-stat">
                <span class="stat-label">验证集</span>
                <span class="stat-value">232张</span>
              </div>
              <div class="dataset-stat">
                <span class="stat-label">测试集</span>
                <span class="stat-value">233张</span>
              </div>
            </div>
            <div class="chart-container">
              <div ref="chartRef" class="disease-chart"></div>
            </div>
          </div>
        </div>
      </div>
      <div class="background-content-section">
        <div class="background-content">
          <div class="background-section">
            <p style="font-size: large;">棉花（Gossypium spp.）作为锦葵科棉属的重要经济作物，兼具纤维、油料、饲料三重价值，是纺织工业核心原料与国家战略物资，经长期驯化形成亚洲棉、非洲棉、陆地棉、海岛棉四大栽培棉种，其中陆地棉因综合特性优异成为全球种植主流。棉花起源于热带地区，传入中国后历经千年发展，如今我国已成为全球最大棉花生产、消费与进口国，产业布局形成 "西北内陆为主、长江与黄河流域为辅" 的格局，新疆为核心主产区，占全国总产量 70% 以上。内蒙古作为我国新兴棉区，依托光照充足、干旱少雨、昼夜温差大的独特气候优势，棉花种植集中于阿拉善盟，自 1996 年试种后逐步规模化发展，推广矮化密植、膜下滴灌等先进技术与优良品种，种植规模和产量稳步提升，成为国内重要的优质棉生产基地，未来还将打造特色棉花产业集群。棉花全生育期易受 40 余种病害侵袭，苗期立枯病、炭疽病，成株期枯萎病、黄萎病，铃期疫病、红腐病等病害危害严重，其中枯萎病、黄萎病被称为 "棉花癌症"，轻则导致减产 20%-30%，重则绝收，同时病害发生与温湿度、土壤、栽培管理等因素密切相关，当前防控面临化学药剂滥用、人工识别效率低误差大、内蒙古棉区病害发生规律复杂、规模化种植下传播快等难点。随着智慧农业发展，基于深度学习的棉花病害智能识别成为破解传统防控难题的关键，尤其针对内蒙古新兴棉区，构建本地化的病害识别系统，既能实现病害早期精准快速识别、提升防控效率、减少农药使用，推动绿色防控，又能填补区域智慧植棉技术空白，为棉田精细化管理提供技术支撑，助力内蒙古棉花产业向智能化、高效化、绿色化转型，对保障棉花产量品质、提升产业竞争力、推动区域农业现代化发展具有重要的理论价值与实践意义。</p>
          </div>
        </div>
      </div>
    </div>

    <el-row :gutter="20" class="diseases-preview" justify="center">
      <el-col :span="24">
        <h2 class="section-title">支持的病害类型</h2>
      </el-col>
      <el-col :xs="12" :sm="8" :md="4" :lg="4" v-for="disease in diseases" :key="disease.id">
        <el-card shadow="hover" class="disease-card">
          <div class="disease-info">
            <div class="disease-image">
              <img :src="getDiseaseImageUrl(disease.image_path)" :alt="disease.cn_name" />
            </div>
            <h4>{{ disease.cn_name }}</h4>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import { getDiseaseList } from '@/api'
import * as echarts from 'echarts'

const router = useRouter()
const diseases = ref([])
const chartRef = ref(null)
let chartInstance = null

const goToDetect = () => {
  router.push('/detect')
}

const goToDiseases = () => {
  router.push('/diseases')
}

const getDiseaseImageUrl = (imagePath) => {
  if (!imagePath) return ''
  return `http://localhost:8000/api/disease-image/${imagePath}`
}

const initChart = () => {
  if (!chartRef.value) return
  
  chartInstance = echarts.init(chartRef.value)
  
  const option = {
    title: {
      text: '各病害类别占比分布',
      left: 'center',
      textStyle: {
        color: '#ffd700',
        fontSize: 16,
        fontWeight: 600
      }
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      },
      formatter: function(params) {
        const data = params[0]
        return `${data.name}<br/>${data.value}张 (${data.data.percent})`
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '60px',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: ['枯萎病', '卷叶病', '灰霉病', '健康', '叶斑病', '青枯病'],
      axisLabel: {
        color: 'rgba(255, 255, 255, 0.9)',
        fontSize: 12
      },
      axisLine: {
        lineStyle: {
          color: 'rgba(255, 255, 255, 0.3)'
        }
      }
    },
    yAxis: {
      type: 'value',
      name: '图片数量',
      nameTextStyle: {
        color: 'rgba(255, 255, 255, 0.8)',
        fontSize: 12
      },
      axisLabel: {
        color: 'rgba(255, 255, 255, 0.8)',
        fontSize: 11
      },
      axisLine: {
        lineStyle: {
          color: 'rgba(255, 255, 255, 0.3)'
        }
      },
      splitLine: {
        lineStyle: {
          color: 'rgba(255, 255, 255, 0.1)'
        }
      }
    },
    series: [
      {
        name: '图片数量',
        type: 'bar',
        data: [
          { value: 952, percent: '39.3%' },
          { value: 418, percent: '17.3%' },
          { value: 80, percent: '3.3%' },
          { value: 257, percent: '10.6%' },
          { value: 228, percent: '9.4%' },
          { value: 488, percent: '20.1%' }
        ],
        itemStyle: {
          color: function(params) {
            const colors = [
              '#ff6b6b',
              '#4ecdc4',
              '#45b7d1',
              '#96ceb4',
              '#ffeaa7',
              '#dda0dd'
            ]
            return colors[params.dataIndex]
          },
          borderRadius: [4, 4, 0, 0]
        },
        label: {
          show: true,
          position: 'top',
          color: 'white',
          fontSize: 12,
          fontWeight: 600,
          formatter: function(params) {
            return `${params.value}张`
          }
        },
        barWidth: '50%'
      }
    ]
  }
  
  chartInstance.setOption(option)
}

onMounted(async () => {
  try {
    const response = await getDiseaseList()
    diseases.value = response.diseases.filter(disease => disease.cn_name !== '健康')
  } catch (error) {
    console.error('Failed to load diseases:', error)
  }
  
  setTimeout(() => {
    initChart()
  }, 100)
  
  window.addEventListener('resize', () => {
    chartInstance?.resize()
  })
})

onBeforeUnmount(() => {
  chartInstance?.dispose()
  window.removeEventListener('resize', () => {
    chartInstance?.resize()
  })
})
</script>

<style scoped>
.home {
  padding: 0;
}

.hero-section {
  display: flex;
  flex-direction: column;
  background: linear-gradient(135deg, #2c5aa0 0%, #3a7bd5 100%);
  color: white;
  margin-bottom: 2px;
  position: relative;
  overflow: hidden;
  z-index: 1;
}

.hero-content {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  padding: 12px 60px;
  position: relative;
  z-index: 1;
  min-height: 400px;
}

.background-content-section {
  padding: 0 60px 40px;
  position: relative;
  z-index: 0;
}

.background-label-wrapper {
  margin-top: 20px;
  max-width: 455px;
}

.background-label {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  color: #ffd700;
  font-size: 14px;
  font-weight: 500;
  border: 2px solid rgba(255, 215, 0, 0.5);
  border-radius: 8px;
  padding: 8px 16px;
  background: rgba(255, 215, 0, 0.1);
  backdrop-filter: blur(5px);
  width: 100%;
  box-sizing: border-box;
  justify-content: center;
}

.background-label .el-icon {
  font-size: 16px;
  color: #ffd700;
}

.background-content {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  padding: 20px;
  line-height: 1.8;
  position: relative;
  z-index: 1;
}

.background-section {
  margin-bottom: 16px;
}

.background-section:last-child {
  margin-bottom: 0;
}

.background-section h4 {
  margin: 0 0 8px 0;
  font-size: 15px;
  font-weight: 600;
  color: #ffd700;
}

.background-section p {
  margin: 0;
  font-size: 13px;
  line-height: 1.7;
  opacity: 0.95;
  color: rgba(255, 255, 255, 0.95);
}

.hero-section::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><pattern id="grid" width="10" height="10" patternUnits="userSpaceOnUse"><path d="M 10 0 L 0 0 0 10" fill="none" stroke="rgba(255,255,255,0.1)" stroke-width="0.5"/></pattern></defs><rect width="100" height="100" fill="url(%23grid)"/></svg>');
  opacity: 0.3;
  pointer-events: none;
  z-index: 0;
}

.hero-main {
  text-align: left;
  position: relative;
  z-index: 1;
  max-width: 600px;
}

.hero-middle {
  flex: 1;
  padding: 0 30px;
  position: relative;
  z-index: 1;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.chart-container {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  padding: 15px;
  backdrop-filter: blur(10px);
  flex: 1;
  min-height: 300px;
}

.disease-chart {
  width: 100%;
  height: 100%;
  min-height: 280px;
}

.hero-actions {
  display: flex;
  flex-direction: row;
  gap: 16px;
  align-items: center;
}

.dataset-info {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  padding: 15px 20px;
  backdrop-filter: blur(10px);
}

.chart-container {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 8px;
  padding: 10px;
  margin-top: 15px;
}

.disease-chart {
  width: 100%;
  height: 280px;
}

.dataset-info h3 {
  margin: 0 0 16px 0;
  color: #ffd700;
  font-size: 18px;
  font-weight: 600;
  text-align: center;
}

.dataset-stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin-bottom: 15px;
  padding-bottom: 11px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.2);
  max-width: 600px;
  margin-left: auto;
  margin-right: auto;
}

.dataset-stat {
  text-align: center;
}

.stat-label {
  display: block;
  font-size: 13px;
  color: rgba(255, 255, 255, 0.8);
  margin-bottom: 4px;
}

.stat-value {
  display: block;
  font-size: 16px;
  font-weight: 600;
  color: white;
}

.title {
  font-size: 36px;
  margin-bottom: 16px;
  font-weight: 700;
  position: relative;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
  max-width: 500px;
}

.subtitle {
  font-size: 18px;
  margin-bottom: 30px;
  opacity: 0.9;
  font-weight: 400;
  position: relative;
}

.stats {
  display: flex;
  justify-content: flex-start;
  gap: 50px;
  margin-bottom: 30px;
  position: relative;
}

.action-btn {
  width: 220px;
  height: 80px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.95);
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-radius: 16px;
  transition: all 0.3s ease;
  padding: 12px 16px;
  text-align: center;
  margin: 0 !important;
  margin-left: 0 !important;
  margin-right: 0 !important;
}

.action-btn >>> span {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  margin: 0 !important;
}

.action-btn:hover {
  transform: translateX(-8px);
  background: linear-gradient(135deg, #ffd700 0%, #ffb347 100%);
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.25);
}

.action-btn:hover .action-icon {
  color: #2c5aa0;
}

.action-btn:hover .action-text {
  color: #2c5aa0;
}

.action-btn:hover .action-desc {
  color: #2c5aa0;
  opacity: 0.8;
}

.action-icon {
  font-size: 28px;
  color: #409eff;
  margin-bottom: 4px;
  transition: color 0.3s ease;
}

.action-text {
  font-size: 16px;
  font-weight: 600;
  color: #2c3e50;
  transition: color 0.3s ease;
}

.action-desc {
  font-size: 12px;
  color: #5a6c7d;
  transition: all 0.3s ease;
}

.stats :deep(.el-statistic__head) {
  color: rgba(255, 255, 255, 0.9);
  font-size: 14px;
  font-weight: 500;
}

.stats :deep(.el-statistic__content) {
  color: white;
  font-size: 28px;
  font-weight: 700;
}

.stats :deep(.el-statistic__prefix) {
  margin-right: 4px;
}

.section-title {
  text-align: center;
  margin-bottom: 12px;
  color: #2c3e50;
  font-size: 22px;
  font-weight: 700;
  padding: 0 20px;
}

.diseases-preview {
  margin-top: 8px;
  padding: 0 20px 16px;
}

.diseases-preview :deep(.el-row) {
  display: flex;
  justify-content: center;
}

.disease-card {
  margin-bottom: 16px;
  cursor: pointer;
  transition: all 0.3s ease;
  border-radius: 12px;
  overflow: hidden;
}

.disease-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 6px 12px rgba(0, 0, 0, 0.15);
}

.disease-info {
  text-align: center;
  padding: 12px;
}

.disease-image {
  width: 100%;
  height: 90px;
  overflow: hidden;
  border-radius: 8px;
  margin-bottom: 8px;
  background: #f8f9fa;
}

.disease-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.disease-card:hover .disease-image img {
  transform: scale(1.1);
}

.disease-info h4 {
  margin: 0;
  color: #2c3e50;
  font-size: 15px;
  font-weight: 600;
}

@media (max-width: 992px) {
  .hero-section {
    flex-direction: column;
    padding: 30px 20px;
    min-height: auto;
    gap: 20px;
  }

  .hero-main {
    text-align: center;
  }

  .stats {
    justify-content: center;
  }

  .hero-actions {
    flex-direction: row;
    width: 100%;
    justify-content: center;
  }

  .action-btn {
    width: 160px;
    height: 70px;
  }
}

@media (max-width: 768px) {
  .title {
    font-size: 26px;
  }

  .subtitle {
    font-size: 14px;
  }

  .stats {
    gap: 20px;
    flex-wrap: wrap;
  }

  .stats :deep(.el-statistic__content) {
    font-size: 24px;
  }

  .hero-section {
    padding: 24px 16px;
  }

  .hero-actions {
    flex-direction: column;
    gap: 12px;
  }

  .action-btn {
    width: 100%;
    max-width: 280px;
    height: 64px;
  }

  .action-icon {
    font-size: 24px;
  }

  .action-text {
    font-size: 14px;
  }

  .background-section h4 {
    font-size: 14px;
  }

  .background-section p {
    font-size: 12px;
  }
}
</style>
