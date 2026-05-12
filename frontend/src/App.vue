<template>
  <div id="app">
    <el-container>
      <el-header>
        <div class="header-content">
          <div class="logo">
            <el-icon><Leaf /></el-icon>
            <span>内蒙古棉田棉花病害智能识别系统</span>
          </div>
          <el-menu
            :default-active="activeMenu"
            mode="horizontal"
            router
            class="nav-menu"
          >
            <el-menu-item index="/">首页</el-menu-item>
            <el-menu-item index="/detect">病害识别</el-menu-item>
            <el-menu-item index="/diseases">病害知识</el-menu-item>
            <el-menu-item index="/model-info">模型信息</el-menu-item>
            <el-menu-item index="/statistics">统计信息</el-menu-item>
          </el-menu>
        </div>
      </el-header>
      <el-main>
        <router-view />
      </el-main>
      <el-footer>
        <p>&copy; 2026 内蒙古棉田棉花病害智能识别系统 | 基于 YOLOv11</p>
      </el-footer>
    </el-container>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const activeMenu = computed(() => route.path)
</script>

<style scoped>
#app {
  min-height: 100vh;
  background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
}

.el-container {
  min-height: 100vh;
}

.el-header {
  background: linear-gradient(90deg, #2c5aa0 0%, #3a7bd5 100%);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  padding: 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.header-content {
  max-width: 1400px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  height: 64px;
}

.logo {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 22px;
  font-weight: 600;
  color: white;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.1);
}

.logo .el-icon {
  font-size: 28px;
  color: #ffd700;
}

.nav-menu {
  border: none;
  flex: 1;
  justify-content: flex-end;
  background: transparent !important;
}

.nav-menu .el-menu-item {
  color: rgba(255, 255, 255, 0.9) !important;
  font-weight: 500;
  margin: 0 8px;
  border-radius: 6px;
  transition: all 0.3s ease;
}

.nav-menu .el-menu-item:hover {
  background: rgba(255, 255, 255, 0.1) !important;
  color: white !important;
}

.nav-menu .el-menu-item.is-active {
  background: rgba(255, 255, 255, 0.2) !important;
  color: white !important;
  font-weight: 600;
}

.el-main {
  max-width: 100%;
  margin: 0;
  background-color: transparent;
  padding: 0 20px;
}

.el-footer {
  background: #2c3e50;
  text-align: center;
  color: rgba(255, 255, 255, 0.8);
  padding: 24px;
  margin-top: 5px;
  font-size: 14px;
}
</style>
