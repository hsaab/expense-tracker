/** API response shapes (mirror backend schemas). */

export type AccountOut = {
  id: number
  plaid_account_id: string
  name: string | null
  mask: string | null
  subtype: string | null
  nickname: string | null
  institution_name: string | null
  plaid_item_id: number
}

export type TransactionOut = {
  id: number
  plaid_transaction_id: string
  account_id: number
  amount: number
  date: string
  name: string
  merchant_name: string | null
  category_primary: string | null
  pending: boolean
  account_mask: string | null
}

export type TransactionListResponse = {
  items: TransactionOut[]
  total: number
  page: number
  page_size: number
}

export type SubscriptionOut = {
  id: number
  plaid_stream_id: string
  account_id: number
  merchant_name: string | null
  frequency: string | null
  average_amount: number | null
  last_amount: number | null
  last_date: string | null
  status: string | null
  category_primary: string | null
  rogue_score: number | null
  decision: 'keep' | 'cancel' | 'review' | null
  account_mask: string | null
}

export type CategorySpend = {
  category: string
  amount: number
  percent: number
}

export type AnalyticsSummary = {
  total_spend_30d: number
  total_spend_prev_30d: number
  mom_change_percent: number | null
  by_category: CategorySpend[]
  subscription_count: number
  rogue_flagged_count: number
  potential_monthly_savings: number
}

export type MonthlyTrendPoint = {
  month: string
  amount: number
}

export type DashboardQuickStats = {
  total_spend_30d: number
  subscription_count: number
  rogue_count: number
  potential_monthly_savings: number
}

export type RogueExpenseItem = {
  recurring_stream_id: number
  merchant_name: string | null
  rogue_score: number
  reasons: string[]
  recommendation: string
  potential_monthly_savings: number | null
  alert_type: string
}

export type UnusualTransactionAlert = {
  transaction_id: number
  amount: number
  merchant: string | null
  date: string
  category: string | null
  detail: string
}

export type RogueListResponse = {
  items: RogueExpenseItem[]
  unusual_transactions: UnusualTransactionAlert[]
  potential_monthly_savings_total: number
}
