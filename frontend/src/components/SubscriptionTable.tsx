import type { SubscriptionOut } from '../types/api'

type Props = {
  rows: SubscriptionOut[]
  onDecision: (id: number, decision: 'keep' | 'cancel' | 'review') => void
}

function scoreTone(score: number | null) {
  if (score == null) return 'text-[#26251e]/50'
  if (score >= 60) return 'text-red-600 font-semibold'
  if (score >= 40) return 'text-amber-700 font-medium'
  return 'text-emerald-700'
}

export function SubscriptionTable({ rows, onDecision }: Props) {
  if (!rows.length) {
    return (
      <p className="text-sm text-[#26251e]/60">
        No recurring streams yet. Connect cards and sync — Plaid detects subscriptions from history.
      </p>
    )
  }
  return (
    <div className="overflow-x-auto rounded-xl border border-[#e6e5e0] bg-white">
      <table className="min-w-full text-left text-sm">
        <thead className="bg-[#f2f1ed] text-[#26251e]/70">
          <tr>
            <th className="px-4 py-3 font-medium">Merchant</th>
            <th className="px-4 py-3 font-medium">Card</th>
            <th className="px-4 py-3 font-medium">Frequency</th>
            <th className="px-4 py-3 font-medium">Last amount</th>
            <th className="px-4 py-3 font-medium">Rogue score</th>
            <th className="px-4 py-3 font-medium">Decision</th>
            <th className="px-4 py-3 font-medium">Actions</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((s) => (
            <tr key={s.id} className="border-t border-[#ebeae5]">
              <td className="px-4 py-3 font-medium text-[#26251e]">{s.merchant_name ?? '—'}</td>
              <td className="px-4 py-3 text-[#26251e]/80">•••• {s.account_mask ?? '?'}</td>
              <td className="px-4 py-3">{s.frequency ?? '—'}</td>
              <td className="px-4 py-3">
                ${Math.abs(s.last_amount ?? s.average_amount ?? 0).toFixed(2)}
              </td>
              <td className={`px-4 py-3 ${scoreTone(s.rogue_score)}`}>{s.rogue_score ?? '—'}</td>
              <td className="px-4 py-3 capitalize text-[#26251e]/80">{s.decision ?? '—'}</td>
              <td className="px-4 py-3">
                <div className="flex flex-wrap gap-1">
                  <button
                    type="button"
                    className="rounded border border-[#e6e5e0] px-2 py-1 text-xs hover:bg-[#f2f1ed]"
                    onClick={() => onDecision(s.id, 'keep')}
                  >
                    Keep
                  </button>
                  <button
                    type="button"
                    className="rounded border border-[#e6e5e0] px-2 py-1 text-xs hover:bg-[#f2f1ed]"
                    onClick={() => onDecision(s.id, 'review')}
                  >
                    Review
                  </button>
                  <button
                    type="button"
                    className="rounded border border-red-200 px-2 py-1 text-xs text-red-700 hover:bg-red-50"
                    onClick={() => onDecision(s.id, 'cancel')}
                  >
                    Cancel
                  </button>
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
