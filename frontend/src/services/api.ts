/**
 * HTTP client for the FastAPI backend.
 * In dev, Vite proxies `/api` to the backend (see vite.config.ts).
 */
const API_BASE = import.meta.env.VITE_API_URL ?? ''

async function parseError(res: Response): Promise<string> {
  try {
    const text = await res.text()
    const j = JSON.parse(text)
    return j.detail ?? text
  } catch {
    return res.statusText
  }
}

export async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      'Content-Type': 'application/json',
      ...init?.headers,
    },
  })
  if (!res.ok) {
    throw new Error(await parseError(res))
  }
  if (res.status === 204) {
    return undefined as T
  }
  return res.json() as Promise<T>
}

export function getLinkToken() {
  return api<{ link_token: string }>('/api/plaid/link-token', { method: 'POST' })
}

export function exchangePublicToken(public_token: string) {
  return api<{ item_id: string; message: string }>('/api/plaid/exchange-token', {
    method: 'POST',
    body: JSON.stringify({ public_token }),
  })
}

export function syncTransactions(plaid_item_id?: number) {
  return api<{ added: number; modified: number; removed: number; items_synced: number[] }>(
    '/api/plaid/sync',
    {
      method: 'POST',
      body: JSON.stringify({ plaid_item_id: plaid_item_id ?? null }),
    },
  )
}

export function getAccounts() {
  return api<import('../types/api').AccountOut[]>('/api/accounts')
}

export function getTransactions(params: { page?: number; page_size?: number; account_id?: number; q?: string }) {
  const sp = new URLSearchParams()
  if (params.page) sp.set('page', String(params.page))
  if (params.page_size) sp.set('page_size', String(params.page_size))
  if (params.account_id != null) sp.set('account_id', String(params.account_id))
  if (params.q) sp.set('q', params.q)
  const q = sp.toString()
  return api<import('../types/api').TransactionListResponse>(`/api/transactions${q ? `?${q}` : ''}`)
}

export function getSubscriptions() {
  return api<import('../types/api').SubscriptionOut[]>('/api/subscriptions')
}

export function patchSubscription(id: number, decision: 'keep' | 'cancel' | 'review') {
  return api<import('../types/api').SubscriptionOut>(`/api/subscriptions/${id}`, {
    method: 'PATCH',
    body: JSON.stringify({ decision }),
  })
}

export function getAnalyticsSummary() {
  return api<import('../types/api').AnalyticsSummary>('/api/analytics/summary')
}

export function getAnalyticsTrends() {
  return api<{ points: import('../types/api').MonthlyTrendPoint[] }>('/api/analytics/trends')
}

export function getDashboard() {
  return api<import('../types/api').DashboardQuickStats>('/api/analytics/dashboard')
}

export function getRogueExpenses() {
  return api<import('../types/api').RogueListResponse>('/api/rogue-expenses')
}

export function seedDemoData() {
  return api<{ status: string; accounts?: number; transactions?: number; subscriptions?: number }>(
    '/api/demo/seed',
    { method: 'POST' },
  )
}
