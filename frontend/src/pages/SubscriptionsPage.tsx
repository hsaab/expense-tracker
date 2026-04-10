import { useCallback, useEffect, useState } from 'react'

import { SubscriptionTable } from '../components/SubscriptionTable'
import { getSubscriptions, patchSubscription } from '../services/api'
import type { SubscriptionOut } from '../types/api'

export function SubscriptionsPage() {
  const [rows, setRows] = useState<SubscriptionOut[]>([])
  const [error, setError] = useState<string | null>(null)

  const load = useCallback(() => {
    getSubscriptions()
      .then(setRows)
      .catch((e: Error) => setError(e.message))
  }, [])

  useEffect(() => {
    load()
  }, [load])

  const onDecision = async (id: number, decision: 'keep' | 'cancel' | 'review') => {
    try {
      const updated = await patchSubscription(id, decision)
      setRows((prev) => prev.map((r) => (r.id === id ? updated : r)))
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Update failed')
    }
  }

  const savings = rows.reduce((acc, s) => {
    const amt = Math.abs(s.last_amount ?? s.average_amount ?? 0)
    if ((s.rogue_score ?? 0) >= 60 && s.decision !== 'keep') acc += amt
    return acc
  }, 0)

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-[#26251e]">Subscriptions</h1>
        <p className="mt-1 text-sm text-[#26251e]/60">
          Recurring charges detected by Plaid. Mark keep / review / cancel to track what you intend to drop.
        </p>
        <p className="mt-2 text-sm font-medium text-[#26251e]">
          Rough potential savings (high-risk, not marked keep): ${savings.toFixed(2)}/mo
        </p>
      </div>
      {error ? <p className="text-sm text-red-600">{error}</p> : null}
      <SubscriptionTable rows={rows} onDecision={onDecision} />
    </div>
  )
}
