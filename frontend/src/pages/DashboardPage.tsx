import { useEffect, useState } from 'react'

import { CategoryChart } from '../components/CategoryChart'
import { ExpenseCard } from '../components/ExpenseCard'
import { TrendChart } from '../components/TrendChart'
import { getAnalyticsSummary, getAnalyticsTrends } from '../services/api'
import type { AnalyticsSummary } from '../types/api'

export function DashboardPage() {
  const [summary, setSummary] = useState<AnalyticsSummary | null>(null)
  const [trends, setTrends] = useState<{ month: string; amount: number }[]>([])
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let cancelled = false
    Promise.all([getAnalyticsSummary(), getAnalyticsTrends()])
      .then(([s, t]) => {
        if (!cancelled) {
          setSummary(s)
          setTrends(t.points)
        }
      })
      .catch((e: Error) => {
        if (!cancelled) setError(e.message)
      })
    return () => {
      cancelled = true
    }
  }, [])

  if (error) {
    return (
      <div>
        <h1 className="text-2xl font-semibold text-[#26251e]">Dashboard</h1>
        <p className="mt-4 text-red-600">{error}</p>
        <p className="mt-2 text-sm text-[#26251e]/60">
          Start the API: <code className="rounded bg-[#ebeae5] px-1">cd backend && uvicorn app.main:app --reload</code>
        </p>
      </div>
    )
  }

  if (!summary) {
    return <p className="text-[#26251e]/60">Loading…</p>
  }

  const mom = summary.mom_change_percent
  const momHint =
    mom == null ? undefined : `${mom > 0 ? '+' : ''}${mom}% vs prior 30 days`

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-semibold text-[#26251e]">Dashboard</h1>
        <p className="mt-1 text-sm text-[#26251e]/60">
          Spending across connected Chase cards (last 30 days vs prior period).
        </p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <ExpenseCard title="Spend (30d)" value={`$${summary.total_spend_30d.toFixed(2)}`} hint={momHint} />
        <ExpenseCard
          title="Subscriptions detected"
          value={String(summary.subscription_count)}
          hint="From Plaid recurring streams"
        />
        <ExpenseCard
          title="Rogue flags (≥60)"
          value={String(summary.rogue_flagged_count)}
          variant="warn"
        />
        <ExpenseCard
          title="Potential monthly savings"
          value={`$${summary.potential_monthly_savings.toFixed(2)}`}
          hint="If high-risk subs removed"
          variant="accent"
        />
      </div>

      <div className="grid gap-8 lg:grid-cols-2">
        <section className="rounded-xl border border-[#e6e5e0] bg-white p-6 shadow-sm">
          <h2 className="text-lg font-semibold text-[#26251e]">By category</h2>
          <CategoryChart data={summary.by_category} />
        </section>
        <section className="rounded-xl border border-[#e6e5e0] bg-white p-6 shadow-sm">
          <h2 className="text-lg font-semibold text-[#26251e]">Monthly trend</h2>
          <TrendChart data={trends} />
        </section>
      </div>
    </div>
  )
}
