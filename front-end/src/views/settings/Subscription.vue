<script setup lang="ts">
import { ref } from 'vue'
import UiIcon from '../../components/UiIcon.vue'
import { useUserStore } from '../../stores/user'
import { useUiStore } from '../../stores/ui'

const user = useUserStore()
const ui = useUiStore()

const currentPlan = ref<'free' | 'vip' | 'enterprise'>(user.current?.role === 'vip' ? 'vip' : 'free')

const plans = [
  {
    id: 'free' as const,
    name: '免费版',
    price: '¥0',
    period: '永久免费',
    desc: '体验核心 AI 能力',
    features: [
      { text: '每月 100 次 AI 调用', included: true },
      { text: '基础对话与文档问答', included: true },
      { text: '1GB 文档存储', included: true },
      { text: '联网搜索', included: false },
      { text: '高级模型（GPT-4o/Claude）', included: false },
      { text: 'API 访问', included: false },
    ],
    cta: '当前计划',
  },
  {
    id: 'vip' as const,
    name: 'VIP 个人版',
    price: '¥49',
    period: '/ 月',
    desc: '适合个人深度使用',
    features: [
      { text: '每月 5,000 次 AI 调用', included: true },
      { text: '高级模型（GPT-4o/Claude/DeepSeek）', included: true },
      { text: '50GB 文档存储', included: true },
      { text: '联网搜索', included: true },
      { text: 'AI 绘画（500 张/月）', included: true },
      { text: 'API 访问（10K tokens/天）', included: false },
    ],
    cta: '升级到 VIP',
    recommended: true,
  },
  {
    id: 'enterprise' as const,
    name: '企业版',
    price: '¥299',
    period: '/ 月',
    desc: '为团队协作而生',
    features: [
      { text: '无限 AI 调用', included: true },
      { text: '所有模型 + 自定义接入', included: true },
      { text: '500GB 文档存储', included: true },
      { text: '团队协作空间', included: true },
      { text: '管理后台 + 用量审计', included: true },
      { text: 'API 访问（无限）', included: true },
    ],
    cta: '升级到企业版',
  },
]

const invoices = [
  { id: 'INV-202607-003', date: '2026-07-01', plan: 'VIP 个人版', amount: '¥49.00', status: 'paid' },
  { id: 'INV-202606-003', date: '2026-06-01', plan: 'VIP 个人版', amount: '¥49.00', status: 'paid' },
  { id: 'INV-202605-003', date: '2026-05-01', plan: 'VIP 个人版', amount: '¥49.00', status: 'paid' },
]

const quotaUsed = 29
const quotaTotal = 100

function upgrade(planId: string): void {
  if (planId === currentPlan.value) {
    ui.pushToast('你已经是该计划用户', 'info')
    return
  }
  ui.pushToast(`已切换到 ${planId.toUpperCase()} 计划（占位）`, 'success')
  currentPlan.value = planId as typeof currentPlan.value
}
</script>

<template>
  <div class="subscription">
    <header class="head">
      <h1>订阅与计费</h1>
      <p>管理你的订阅计划、配额与发票</p>
    </header>

    <section class="card current-card" :class="`is-${currentPlan}`">
      <div class="left">
        <div class="badge">
          <UiIcon
            :name="currentPlan === 'enterprise' ? 'shield' : currentPlan === 'vip' ? 'workspace_premium' : 'person'"
            :size="20"
          />
          <span>{{ currentPlan === 'vip' ? 'VIP 用户' : currentPlan === 'enterprise' ? '企业用户' : '免费用户' }}</span>
        </div>
        <h2>{{ user.current?.name }}</h2>
        <p v-if="currentPlan !== 'free'" class="expire">到期时间：2026-08-01 · 自动续费</p>
        <p v-else class="expire">永久免费</p>
      </div>
      <div class="right">
        <div class="quota-label">
          <span>本月配额</span>
          <strong>{{ quotaUsed }} / {{ quotaTotal }}</strong>
        </div>
        <div class="quota-bar">
          <div class="fill" :style="{ width: (quotaUsed / quotaTotal * 100) + '%' }"></div>
        </div>
      </div>
    </section>

    <section class="plans">
      <div
        v-for="p in plans"
        :key="p.id"
        class="plan"
        :class="{ current: p.id === currentPlan, recommended: p.recommended }"
      >
        <div v-if="p.recommended" class="ribbon">推荐</div>
        <h3>{{ p.name }}</h3>
        <div class="price">
          <strong>{{ p.price }}</strong>
          <span>{{ p.period }}</span>
        </div>
        <p class="desc">{{ p.desc }}</p>
        <ul class="features">
          <li v-for="(f, i) in p.features" :key="i" :class="{ off: !f.included }">
            <UiIcon :name="f.included ? 'check_circle' : 'cancel'" :size="16" />
            <span>{{ f.text }}</span>
          </li>
        </ul>
        <button
          class="cta"
          :class="{ primary: p.id !== currentPlan, ghost: p.id === currentPlan }"
          :disabled="p.id === currentPlan"
          @click="upgrade(p.id)"
        >
          {{ p.id === currentPlan ? '当前计划' : p.cta }}
        </button>
      </div>
    </section>

    <section class="card">
      <h3>账单历史</h3>
      <table>
        <thead>
          <tr>
            <th>发票号</th>
            <th>日期</th>
            <th>计划</th>
            <th class="num">金额</th>
            <th>状态</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="i in invoices" :key="i.id">
            <td><strong>{{ i.id }}</strong></td>
            <td>{{ i.date }}</td>
            <td>{{ i.plan }}</td>
            <td class="num">{{ i.amount }}</td>
            <td>
              <span class="status paid">
                <span class="dot"></span>
                已支付
              </span>
            </td>
            <td>
              <button class="row-btn" aria-label="下载发票">下载</button>
            </td>
          </tr>
        </tbody>
      </table>
    </section>
  </div>
</template>

<style scoped>
.subscription {
  max-width: 1100px;
  display: flex;
  flex-direction: column;
  gap: var(--space-5);
}

.head h1 {
  font-size: 24px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.head p {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 4px 0 var(--space-2);
}

.current-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--space-6);
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  gap: var(--space-5);
}

.current-card.is-vip {
  background: linear-gradient(135deg, rgba(99, 102, 241, 0.15), rgba(139, 92, 246, 0.1));
  border-color: var(--border-brand-soft);
}

.current-card.is-enterprise {
  background: linear-gradient(135deg, rgba(245, 158, 11, 0.1), rgba(139, 92, 246, 0.1));
  border-color: rgba(245, 158, 11, 0.3);
}

.badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  background: var(--bg-hover);
  border-radius: var(--radius-full);
  font-size: 12px;
  color: var(--brand-primary);
  font-weight: 500;
}

.current-card.is-vip .badge {
  background: var(--brand-gradient);
  color: #fff;
}

.current-card.is-enterprise .badge {
  background: #F59E0B;
  color: #fff;
}

.current-card h2 {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin: var(--space-2) 0 4px;
}

.current-card .expire {
  font-size: 13px;
  color: var(--text-secondary);
  margin: 0;
}

.right {
  min-width: 220px;
}

.quota-label {
  display: flex;
  justify-content: space-between;
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 6px;
}

.quota-label strong {
  color: var(--text-primary);
}

.quota-bar {
  height: 8px;
  background: var(--bg-hover);
  border-radius: var(--radius-full);
  overflow: hidden;
}

.quota-bar .fill {
  height: 100%;
  background: var(--brand-gradient);
  transition: width 300ms ease-out;
}

.plans {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: var(--space-4);
}

@media (max-width: 900px) {
  .plans { grid-template-columns: 1fr; }
}

.plan {
  position: relative;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  padding: var(--space-5);
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}

.plan.recommended {
  border-color: var(--brand-primary);
  box-shadow: 0 0 0 1px var(--brand-primary);
}

.plan.current {
  border-color: var(--brand-primary);
  background: var(--bg-brand-soft);
}

.ribbon {
  position: absolute;
  top: -10px;
  left: 50%;
  transform: translateX(-50%);
  background: var(--brand-gradient);
  color: #fff;
  font-size: 12px;
  font-weight: 600;
  padding: 4px 12px;
  border-radius: var(--radius-full);
}

.plan h3 {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.price {
  display: flex;
  align-items: baseline;
  gap: 4px;
}

.price strong {
  font-size: 32px;
  font-weight: 700;
  color: var(--text-primary);
  letter-spacing: -0.02em;
}

.price span {
  font-size: 14px;
  color: var(--text-secondary);
}

.desc {
  font-size: 13px;
  color: var(--text-secondary);
  margin: 0;
}

.features {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
  flex: 1;
}

.features li {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: var(--text-primary);
}

.features li.off {
  color: var(--text-disabled);
}

.features li.off :deep(.material-symbols-outlined) {
  color: var(--text-disabled);
}

.cta {
  margin-top: var(--space-2);
  padding: 10px 16px;
  font-size: 14px;
  font-weight: 500;
  border-radius: var(--radius-md);
  transition: transform 150ms, box-shadow 200ms, background 200ms;
}

.cta.primary {
  background: var(--brand-gradient);
  color: #fff;
}

.cta.primary:hover {
  transform: translateY(-1px);
  box-shadow: var(--shadow-brand-soft);
}

.cta.ghost {
  background: var(--bg-hover);
  color: var(--text-secondary);
  cursor: not-allowed;
}

.card {
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  padding: var(--space-5);
}

.card h3 {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--space-3);
}

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

th, td {
  text-align: left;
  padding: 10px 12px;
  border-bottom: 1px solid var(--border-base);
  color: var(--text-secondary);
}

th {
  font-weight: 500;
  color: var(--text-disabled);
  font-size: 12px;
}

td.num, th.num {
  text-align: right;
  font-variant-numeric: tabular-nums;
}

td strong {
  color: var(--text-primary);
  font-weight: 500;
}

.status {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 2px 8px;
  border-radius: var(--radius-sm);
  font-size: 12px;
  font-weight: 500;
}

.status.paid {
  color: var(--text-success);
  background: rgba(34, 197, 94, 0.1);
}

.status .dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: currentColor;
}

.row-btn {
  padding: 4px 10px;
  font-size: 12px;
  color: var(--text-link);
  background: var(--bg-brand-soft);
  border-radius: var(--radius-sm);
  transition: background 150ms;
}

.row-btn:hover {
  background: rgba(99, 102, 241, 0.2);
}
</style>
