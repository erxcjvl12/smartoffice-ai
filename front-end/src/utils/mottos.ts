/**
 * 座右铭候选库
 * 来自经典语录 + 项目文化，控制在 30 字以内更易记
 */
export const MOTTOS: readonly string[] = [
  '用智能，让工作更轻松',
  'Stay hungry, stay foolish.',
  '代码改变世界，AI 创造未来',
  '凡是过往，皆为序章',
  '持续学习，持续创造',
  '让每一行代码都有温度',
  '把复杂留给自己，把简单交给用户',
  '效率即自由',
  '简单可信赖',
  'Less, but better.',
  '知行合一',
  'Think different, ship faster.',
] as const

/**
 * 根据用户 ID 稳定地选取一条座右铭（保证同一个人看到的不会每次刷新都变）
 */
export function pickMotto(seed: string | number | undefined): string {
  if (!seed) return MOTTOS[0]
  const str = String(seed)
  let hash = 0
  for (let i = 0; i < str.length; i++) {
    hash = (hash * 31 + str.charCodeAt(i)) >>> 0
  }
  return MOTTOS[hash % MOTTOS.length]
}
