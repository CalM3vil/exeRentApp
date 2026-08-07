<script setup>
import { ref, onMounted, computed } from 'vue'
import { getHouses, getHouse } from '../api'
import AIChat from '../components/AIChat.vue'
import { showToast } from 'vant'

const houses = ref([])
const loading = ref(false)
const activeTab = ref(0)
const activeCategory = ref('')
const keyword = ref('')
const searchValue = ref('')

const chatOpen = ref(false)
const detailOpen = ref(false)
const detail = ref(null)

const categories = ['合租', '独卫主卧', '整租1居', '整租2-3居', '小客厅', '大客厅', '短租', '押金0首付']
const categoryIcons = ['people', 'home-o', 'wap-home', 'building-o', 'bar-chart-o', 'flower-o', 'clock-o', 'gold-coin-o']

const banners = [
  { img: '/static/images/house3.jpg', text: '新人首月 5 折', sub: '注册立享租房补贴' },
  { img: '/static/images/house7.jpg', text: '押金 0 首付', sub: '低门槛拎包入住' },
  { img: '/static/images/house20.jpg', text: 'CBD 品质公寓', sub: '珠江新城高端精选' },
]

const services = [
  { icon: 'manager-o', color: '#16b47e', name: '硅谷家服', desc: '专业保洁维修' },
  { icon: 'tv-o', color: '#2f7cf6', name: '硅谷智能', desc: '智能门锁家电' },
  { icon: 'medal-o', color: '#ffb300', name: '谷粒优选', desc: '精英企业专享' },
  { icon: 'translate', color: '#9c6bff', name: 'English', desc: 'Foreigner Friendly' },
]

const serviceCards = [
  { title: '精英', sub: '企业租房认证', color: '#0d9a6b' },
  { title: '企业', sub: '整租团建定制', color: '#2f7cf6' },
  { title: 'English', sub: '双语服务', color: '#ffb300' },
  { title: '谷粒', sub: '积分换好礼', color: '#ff5722' },
]

async function loadHouses() {
  loading.value = true
  try {
    const data = await getHouses({
      category: activeCategory.value,
      keyword: keyword.value,
    })
    houses.value = data.items
  } catch (e) {
    showToast('加载失败，请检查后端服务')
  } finally {
    loading.value = false
  }
}

function onSearch() {
  keyword.value = searchValue.value.trim()
  loadHouses()
}

function onCategory(name) {
  activeCategory.value = activeCategory.value === name ? '' : name
  loadHouses()
}

async function openDetail(id) {
  detailOpen.value = true
  detail.value = null
  detail.value = await getHouse(id)
}

onMounted(loadHouses)
</script>

<template>
  <div class="home">
    <!-- 1. 顶部：定位 + 搜索 + AI 按钮 -->
    <header class="topbar">
      <div class="location">
        <van-icon name="location-o" size="14" color="#16b47e" />
        <span>广州</span>
        <van-icon name="arrow-down" size="10" />
      </div>
      <div class="search">
        <van-icon name="search" size="15" color="#bbb" />
        <input v-model="searchValue" placeholder="搜索房源 / 小区 / 地铁站" @keyup.enter="onSearch" />
      </div>
      <div class="ai-btn" @click="chatOpen = true">
        <span>AI</span>
        <i>找房</i>
      </div>
    </header>

    <!-- 2. 运营 Banner -->
    <section class="banner">
      <van-swipe :autoplay="3500" indicator-color="#fff" style="border-radius: 12px; overflow: hidden">
        <van-swipe-item v-for="b in banners" :key="b.text">
          <div class="banner-item" :style="{ backgroundImage: `url(${b.img})` }">
            <div class="banner-mask" />
            <div class="banner-text">
              <p class="banner-title">{{ b.text }}</p>
              <p class="banner-sub">{{ b.sub }}</p>
            </div>
          </div>
        </van-swipe-item>
      </van-swipe>
    </section>

    <!-- 3. 金刚位 2x4 -->
    <section class="grid-sec">
      <div class="cate-grid">
        <div
          v-for="(c, i) in categories"
          :key="c"
          class="cate-item"
          :class="{ active: activeCategory === c }"
          @click="onCategory(c)"
        >
          <div class="cate-icon">
            <van-icon :name="categoryIcons[i]" size="22" />
          </div>
          <span>{{ c }}</span>
        </div>
      </div>
    </section>

    <!-- 4. 服务与计划 -->
    <section class="service-sec">
      <div class="service-grid">
        <div v-for="s in services" :key="s.name" class="service-item">
          <van-icon :name="s.icon" size="22" :color="s.color" />
          <p class="s-name">{{ s.name }}</p>
          <p class="s-desc">{{ s.desc }}</p>
        </div>
      </div>
      <div class="plan-row">
        <div v-for="c in serviceCards" :key="c.title" class="plan-card" :style="{ background: c.color }">
          <span>{{ c.title }}</span>
          <i>{{ c.sub }}</i>
        </div>
      </div>
      <div class="entrust">
        <span>业主委托 · 免费上门评估</span>
        <van-button size="mini" round color="#16b47e" plain>我要委托</van-button>
      </div>
    </section>

    <!-- 5. 周边房源推荐 -->
    <section class="list-sec">
      <div class="list-head">
        <h3>周边房源推荐</h3>
        <span v-if="activeCategory || keyword" class="filter-tip" @click="onCategory('')">
          当前筛选：{{ activeCategory || keyword }} ✕
        </span>
      </div>
      <van-loading v-if="loading" size="24" color="#16b47e" class="list-loading" />
      <div v-else-if="!houses.length" class="empty">没有找到匹配的房源</div>
      <div v-else class="house-grid">
        <div v-for="h in houses" :key="h.id" class="house-card" @click="openDetail(h.id)">
          <div class="house-img-wrap">
            <img :src="h.image" :alt="h.title" loading="lazy" />
            <span class="house-region">{{ h.region }}</span>
            <span class="house-tag">{{ h.category }}</span>
          </div>
          <div class="house-info">
            <p class="house-price">¥{{ h.price }}<i>/月</i></p>
            <p class="house-title">{{ h.title }}</p>
            <p class="house-meta">{{ h.landmark }} · {{ h.area_sqm }}㎡ · {{ h.bedrooms }}室{{ h.living_room }}厅</p>
            <div class="house-tags">
              <span v-for="t in h.tags.slice(0, 3)" :key="t" class="tag">{{ t }}</span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 6. 底部 TabBar -->
    <van-tabbar v-model="activeTab" active-color="#16b47e" inactive-color="#8a8f99" safe-area-inset-bottom>
      <van-tabbar-item icon="home-o">首页</van-tabbar-item>
      <van-tabbar-item icon="chat-o">消息</van-tabbar-item>
      <van-tabbar-item icon="todo-list-o">社区</van-tabbar-item>
      <van-tabbar-item icon="user-o">我的</van-tabbar-item>
    </van-tabbar>

    <!-- AI 聊天抽屉 -->
    <AIChat v-model="chatOpen" />

    <!-- 房源详情 -->
    <van-popup v-model:show="detailOpen" position="bottom" round :style="{ height: '70%' }">
      <div v-if="detail" class="detail">
        <img :src="detail.image" class="detail-img" alt="" />
        <div class="detail-body">
          <p class="detail-price">¥{{ detail.price }}<i>/月</i></p>
          <h3>{{ detail.title }}</h3>
          <p class="detail-meta">
            {{ detail.region }} {{ detail.landmark }} · {{ detail.type }} ·
            {{ detail.bedrooms }}室{{ detail.living_room }}厅{{ detail.bathrooms }}卫 ·
            {{ detail.area_sqm }}㎡ · {{ detail.orientation }} · {{ detail.floor }}
          </p>
          <div class="detail-tags">
            <span v-for="t in detail.tags" :key="t" class="tag">{{ t }}</span>
          </div>
          <p class="detail-desc">{{ detail.description }}</p>
          <div class="detail-fac">
            <span v-for="f in detail.facilities" :key="f">✓ {{ f }}</span>
          </div>
          <p class="detail-deposit">押金：{{ detail.deposit }} · 租期：{{ detail.rent_term }}</p>
          <van-button block round color="#16b47e" class="detail-btn" @click="showToast('预约成功，顾问将尽快联系你')">
            立即预约看房
          </van-button>
        </div>
      </div>
    </van-popup>
  </div>
</template>

<style scoped>
.home { padding-bottom: 60px; }

/* topbar */
.topbar {
  position: sticky;
  top: 0;
  z-index: 10;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  background: #fff;
}
.location {
  display: flex;
  align-items: center;
  gap: 2px;
  font-size: 13px;
  font-weight: 600;
  white-space: nowrap;
}
.search {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 6px;
  background: #f2f3f5;
  border-radius: 18px;
  padding: 7px 12px;
}
.search input {
  flex: 1;
  border: none;
  outline: none;
  background: transparent;
  font-size: 13px;
}
.ai-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  width: 42px;
  height: 42px;
  border-radius: 50%;
  background: linear-gradient(135deg, #16b47e, #0d9a6b);
  color: #fff;
  box-shadow: 0 4px 10px rgba(22, 180, 126, 0.35);
  flex-shrink: 0;
}
.ai-btn span { font-size: 13px; font-weight: 700; line-height: 1; }
.ai-btn i { font-style: normal; font-size: 9px; line-height: 1; margin-top: 2px; }

/* banner */
.banner { padding: 0 12px 4px; }
.banner-item {
  height: 132px;
  border-radius: 12px;
  background-size: cover;
  background-position: center;
  position: relative;
  display: flex;
  align-items: flex-end;
}
.banner-mask {
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, transparent 30%, rgba(0, 0, 0, 0.45));
  border-radius: 12px;
}
.banner-text { position: relative; padding: 0 14px 12px; color: #fff; }
.banner-title { font-size: 17px; font-weight: 700; }
.banner-sub { font-size: 11px; opacity: 0.9; margin-top: 2px; }

/* category grid */
.grid-sec {
  margin: 10px 12px;
  background: #fff;
  border-radius: var(--radius);
  padding: 10px 4px;
}
.cate-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px 4px; }
.cate-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
  font-size: 12px;
  color: #444;
  padding: 4px 0;
}
.cate-icon {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  background: #e9f7f0;
  color: #16b47e;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: 0.15s;
}
.cate-item.active .cate-icon { background: #16b47e; color: #fff; }
.cate-item.active { color: #16b47e; font-weight: 600; }

/* service */
.service-sec {
  margin: 0 12px 10px;
  background: #fff;
  border-radius: var(--radius);
  padding: 12px 10px;
}
.service-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; }
.service-item {
  text-align: center;
  padding: 6px 2px;
}
.s-name { font-size: 12px; font-weight: 600; margin-top: 5px; }
.s-desc { font-size: 10px; color: #999; margin-top: 2px; }
.plan-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin-top: 6px; }
.plan-card {
  border-radius: 8px;
  color: #fff;
  padding: 9px 8px;
  display: flex;
  flex-direction: column;
}
.plan-card span { font-size: 13px; font-weight: 700; }
.plan-card i { font-style: normal; font-size: 10px; opacity: 0.9; margin-top: 2px; }
.entrust {
  margin-top: 12px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #f2fbf7;
  border: 1px dashed #16b47e;
  border-radius: 8px;
  padding: 8px 12px;
  font-size: 12px;
  color: #0d9a6b;
}

/* house list */
.list-sec { padding: 4px 12px 0; }
.list-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 10px;
}
.list-head h3 { font-size: 16px; }
.filter-tip {
  font-size: 11px;
  color: #16b47e;
  background: #e9f7f0;
  padding: 3px 8px;
  border-radius: 10px;
  cursor: pointer;
}
.list-loading { display: flex; justify-content: center; padding: 30px 0; }
.empty { text-align: center; color: #999; font-size: 13px; padding: 40px 0; }
.house-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.house-card {
  background: #fff;
  border-radius: 10px;
  overflow: hidden;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.06);
  cursor: pointer;
}
.house-img-wrap { position: relative; }
.house-img-wrap img { width: 100%; height: 104px; object-fit: cover; display: block; }
.house-region {
  position: absolute;
  left: 6px;
  top: 6px;
  background: rgba(0, 0, 0, 0.45);
  color: #fff;
  font-size: 10px;
  padding: 2px 7px;
  border-radius: 4px;
}
.house-tag {
  position: absolute;
  right: 6px;
  top: 6px;
  background: #fff;
  color: #16b47e;
  font-size: 10px;
  padding: 2px 6px;
  border-radius: 4px;
}
.house-info { padding: 7px 9px 9px; }
.house-price { color: var(--color-price); font-size: 16px; font-weight: 700; }
.house-price i { font-style: normal; font-size: 10px; font-weight: 400; color: #999; }
.house-title {
  font-size: 13px;
  font-weight: 500;
  margin-top: 3px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.house-meta { font-size: 10.5px; color: #999; margin-top: 3px; }
.house-tags { margin-top: 5px; display: flex; gap: 5px; flex-wrap: wrap; }
.tag {
  font-size: 10px;
  color: #16b47e;
  background: #e9f7f0;
  padding: 1px 6px;
  border-radius: 4px;
}

/* detail */
.detail-img { width: 100%; height: 180px; object-fit: cover; display: block; }
.detail-body { padding: 14px 16px 20px; }
.detail-price { color: var(--color-price); font-size: 22px; font-weight: 700; }
.detail-price i { font-style: normal; font-size: 12px; font-weight: 400; color: #999; }
.detail-body h3 { font-size: 17px; margin: 6px 0; }
.detail-meta { font-size: 12px; color: #666; line-height: 1.7; }
.detail-tags { display: flex; gap: 6px; flex-wrap: wrap; margin-top: 8px; }
.detail-desc { font-size: 13px; color: #555; line-height: 1.7; margin-top: 10px; }
.detail-fac {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
  margin-top: 10px;
}
.detail-fac span { font-size: 11px; background: #f2f3f5; border-radius: 4px; padding: 3px 7px; }
.detail-deposit { font-size: 12px; color: #ffb300; margin-top: 10px; font-weight: 500; }
.detail-btn { margin-top: 14px; }
</style>
