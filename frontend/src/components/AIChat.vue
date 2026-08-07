<script setup>
import { ref, computed, nextTick, watch } from 'vue'
import { sendChat } from '../api'
import { showToast } from 'vant'

const props = defineProps({ modelValue: Boolean })
const emit = defineEmits(['update:modelValue'])

const visible = computed(() => props.modelValue)
const messages = ref([])
const input = ref('')
const loading = ref(false)
const listRef = ref(null)

const suggestions = [
  '天河区 5000 元以内的两居室',
  '想找独卫主卧，适合女生',
  '琶洲附近的一居室',
  '有没有押金 0 首付的？',
]

function pushMsg(role, content, houses = []) {
  messages.value.push({ role, content, houses })
}

function scrollBottom() {
  nextTick(() => {
    if (listRef.value) listRef.value.scrollTop = listRef.value.scrollHeight
  })
}

async function send(text) {
  const question = (text ?? input.value).trim()
  if (!question || loading.value) return
  pushMsg('user', question)
  input.value = ''
  loading.value = true
  scrollBottom()
  try {
    const res = await sendChat(question)
    pushMsg('ai', res.answer || '抱歉，我没有理解您的问题～', res.houses || [])
  } catch (e) {
    pushMsg('ai', '网络开小差了，请稍后再试～')
  } finally {
    loading.value = false
    scrollBottom()
  }
}

watch(visible, v => {
  if (v && messages.value.length === 0) {
    pushMsg(
      'ai',
      '你好，我是 AI 找房助手 🤖\n我可以帮你按区域、价格、户型等条件筛选房源，并为你推荐最合适的房子。试试下面的问题，或直接输入你的需求吧！',
    )
  }
})

defineExpose({ send })
</script>

<template>
  <van-popup
    :show="visible"
    position="right"
    :style="{ width: '88%', height: '100%' }"
    @update:show="emit('update:modelValue', $event)"
  >
    <div class="chat">
      <div class="chat-head">
        <span class="chat-ai">AI</span>
        <div class="chat-head-info">
          <p class="chat-title">AI 智能找房助手</p>
          <p class="chat-sub">基于向量库召回 · RAG 实时查询</p>
        </div>
        <van-icon name="cross" size="20" @click="emit('update:modelValue', false)" />
      </div>

      <div ref="listRef" class="chat-body">
        <template v-for="(m, i) in messages" :key="i">
          <div class="msg-row" :class="m.role">
            <div class="avatar">{{ m.role === 'user' ? '我' : 'AI' }}</div>
            <div class="msg-main">
              <div class="bubble">{{ m.content }}</div>
              <div v-if="m.houses && m.houses.length" class="refs">
                <div
                  v-for="h in m.houses"
                  :key="h.id"
                  class="ref-card"
                  @click="showToast(`已找到「${h.title}」`)"
                >
                  <span class="ref-region">{{ h.region }}</span>
                  <span class="ref-title">{{ h.title }}</span>
                  <span class="ref-price">¥{{ h.price }}<i>/月</i></span>
                  <span class="ref-tag">{{ h.category }}</span>
                </div>
              </div>
            </div>
          </div>
          <div v-if="loading && i === messages.length - 1" class="msg-row ai">
            <div class="avatar">AI</div>
            <div class="bubble typing"><van-loading type="spinner" size="16" /></div>
          </div>
        </template>
      </div>

      <div class="chat-sugs" v-if="!messages.some(m => m.role === 'user')">
        <p class="sugs-tip">试试这样问：</p>
        <div v-for="s in suggestions" :key="s" class="sug-chip" @click="send(s)">{{ s }}</div>
      </div>

      <div class="chat-foot">
        <van-field v-model="input" placeholder="告诉我你的租房需求…" :disabled="loading" @keyup.enter="send()" />
        <van-button type="primary" size="small" round color="#16b47e" :loading="loading" @click="send()">
          发送
        </van-button>
      </div>
    </div>
  </van-popup>
</template>

<style scoped>
.chat {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: #f5f6f7;
}
.chat-head {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 14px 16px;
  background: linear-gradient(135deg, #16b47e, #0d9a6b);
  color: #fff;
}
.chat-ai {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: #fff;
  color: var(--color-primary);
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.chat-head-info { flex: 1; }
.chat-title { font-size: 15px; font-weight: 600; }
.chat-sub { font-size: 11px; opacity: 0.85; margin-top: 2px; }
.chat-body {
  flex: 1;
  overflow-y: auto;
  padding: 14px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}
.msg-row { display: flex; gap: 8px; align-items: flex-start; }
.msg-row.user { flex-direction: row-reverse; }
.avatar {
  width: 30px;
  height: 30px;
  border-radius: 8px;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 600;
  color: #fff;
}
.msg-row.ai .avatar { background: var(--color-primary); }
.msg-row.user .avatar { background: #9aa0a6; }
.msg-main { max-width: 78%; }
.bubble {
  padding: 10px 12px;
  border-radius: 10px;
  font-size: 13.5px;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-word;
}
.msg-row.ai .bubble {
  background: #fff;
  border-top-left-radius: 2px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
}
.msg-row.user .bubble {
  background: var(--color-primary);
  color: #fff;
  border-top-right-radius: 2px;
}
.typing { min-width: 50px; }
.refs { margin-top: 8px; display: flex; flex-direction: column; gap: 8px; }
.ref-card {
  background: #fff;
  border: 1px solid #e8eef0;
  border-radius: 10px;
  padding: 9px 10px;
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 2px 8px;
  font-size: 12px;
  cursor: pointer;
}
.ref-region {
  grid-column: 1;
  font-size: 10.5px;
  color: #999;
}
.ref-title {
  grid-column: 1;
  color: #333;
  font-weight: 500;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.ref-price { grid-row: 1 / span 2; grid-column: 2; color: var(--color-price); font-weight: 700; }
.ref-price i { font-style: normal; font-size: 10px; }
.ref-tag {
  grid-column: 1 / span 2;
  justify-self: start;
  background: #e7f7f0;
  color: var(--color-primary);
  border-radius: 4px;
  padding: 1px 6px;
  font-size: 10px;
}
.chat-sugs {
  padding: 10px 14px;
  background: #fff;
  border-top: 1px solid #eee;
}
.sugs-tip { font-size: 11px; color: #999; margin-bottom: 8px; }
.sug-chip {
  display: inline-block;
  margin: 0 8px 8px 0;
  padding: 6px 12px;
  background: #eef6f2;
  color: #0d9a6b;
  border-radius: 16px;
  font-size: 12px;
  cursor: pointer;
}
.chat-foot {
  display: flex;
  gap: 8px;
  align-items: center;
  padding: 10px 12px;
  background: #fff;
  border-top: 1px solid #eee;
}
.chat-foot :deep(.van-field) { background: #f5f6f7; border-radius: 20px; }
</style>
