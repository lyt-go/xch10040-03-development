<template>
  <div class="app-shell">
    <aside class="app-side">
      <h1 class="app-title">海洋牧场智能养殖决策系统</h1>
      <nav class="nav-list">
        <RouterLink v-for="item in navItems" :key="item.path" :to="item.path" class="nav-item">
          {{ item.label }}
        </RouterLink>
      </nav>
    </aside>
    <main class="app-main">
      <header class="app-head">
        <span class="head-desc">养殖工程师、水质监测员和渔场管理师共同管理海洋牧场养殖环境，监测水质参数，AI模型预测赤潮与病害风险后按规程生成预警。</span>
      </header>
      <RouterView :key="$route.path" />
    </main>
  </div>
</template>

<script setup lang="ts">
const navItems = [{ label: "运营概览", path: "/" }, { label: "牧场档案", path: "/ranch_register" }, { label: "水质监测", path: "/water_quality" }, { label: "赤潮监测", path: "/red_tide_monitor" }, { label: "投喂计划", path: "/feed_plan" }, { label: "投喂记录", path: "/feed_record" }, { label: "生长数据", path: "/growth_data" }, { label: "病害记录", path: "/disease_record" }, { label: "用药管理", path: "/medicine_use" }, { label: "海流数据", path: "/current_data" }, { label: "网箱设备", path: "/cage_device" }, { label: "网箱巡检", path: "/cage_inspect" }, { label: "收获计划", path: "/harvest_plan" }, { label: "水下摄像", path: "/underwater_video" }, { label: "海况预警", path: "/ocean_condition" }, { label: "风险预测", path: "/ai_risk_predict" }, { label: "增氧设备", path: "/oxygen_aerator" }, { label: "饵料供应", path: "/bait_supply" }, { label: "浮游生物", path: "/plankton_survey" }, { label: "海底传感器", path: "/submarine_sensor" }, { label: "环境日志", path: "/environmental_log" }]
</script>
