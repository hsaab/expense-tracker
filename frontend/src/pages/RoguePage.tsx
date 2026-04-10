import { useEffect, useState } from 'react'

import { RogueAlertCardRecurring, RogueAlertCardSpike } from '../components/RogueAlertCard'
import { getRogueExpenses } from '../services/api'
import type { RogueListResponse } from '../types/api'

export function RoguePage() {
  const [data, setData] = useState<RogueListResponse | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    getRogueExpenses()
      .then(setData)
      .catch((e: Error) => setError(e.message))
  }, [])

  if (error) {
    return <p className="text-red-600">{error}</p>
  }
  if (!data) {
    return <p className="text-[#26251e]/60">Loading…</p>
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-semibold text-[#26251e]">Rogue expenses</h1>
        <p className="mt-1 text-sm text-[#26251e]/60">
          Subscriptions and one-off charges that stand out vs your patterns.
        </p>
        <p className="mt-2 text-sm font-medium text-[#f54e00]">
          Total potential monthly savings (estimated): ${data.potential_monthly_savings_total.toFixed(2)}
        </p>
      </div>

      <section className="space-y-4">
        <h2 className="text-lg font-semibold text-[#26251e]">Subscription alerts</h2>
        {!data.items.length ? (
          <p className="text-sm text-[#26251e]/60">No subscription alerts right now.</p>
        ) : (
          <div className="grid gap-4 md:grid-cols-2">
            {data.items.map((item) => (
              <RogueAlertCardRecurring key={item.recurring_stream_id} item={item} />
            ))}
          </div>
        )}
      </section>

      <section className="space-y-4">
        <h2 className="text-lg font-semibold text-[#26251e]">Unusual one-time charges</h2>
        {!data.unusual_transactions.length ? (
          <p className="text-sm text-[#26251e]/60">No large outliers detected in the last 90 days.</p>
        ) : (
          <div className="grid gap-4 md:grid-cols-2">
            {data.unusual_transactions.map((s) => (
              <RogueAlertCardSpike key={s.transaction_id} spike={s} />
            ))}
          </div>
        )}
      </section>
    </div>
  )
}
