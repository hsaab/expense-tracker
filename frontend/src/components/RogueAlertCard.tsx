import type { RogueExpenseItem, UnusualTransactionAlert } from '../types/api'

type RecurringProps = { item: RogueExpenseItem }

export function RogueAlertCardRecurring({ item }: RecurringProps) {
  return (
    <article className="rounded-xl border border-[#e6e5e0] bg-white p-4 shadow-sm">
      <div className="flex flex-wrap items-start justify-between gap-2">
        <div>
          <h3 className="font-semibold text-[#26251e]">{item.merchant_name ?? 'Unknown merchant'}</h3>
          <p className="text-xs uppercase tracking-wide text-[#26251e]/50">{item.alert_type.replace(/_/g, ' ')}</p>
        </div>
        <span className="rounded-full bg-[#f54e00]/10 px-3 py-1 text-sm font-semibold text-[#f54e00]">
          Score {item.rogue_score}
        </span>
      </div>
      <ul className="mt-3 list-inside list-disc text-sm text-[#26251e]/80">
        {item.reasons.map((r, i) => (
          <li key={i}>{r}</li>
        ))}
      </ul>
      <p className="mt-3 text-sm text-[#26251e]/70">{item.recommendation}</p>
      {item.potential_monthly_savings != null ? (
        <p className="mt-2 text-sm font-medium text-[#26251e]">
          Est. monthly if removed: ${item.potential_monthly_savings.toFixed(2)}
        </p>
      ) : null}
    </article>
  )
}

type SpikeProps = { spike: UnusualTransactionAlert }

export function RogueAlertCardSpike({ spike }: SpikeProps) {
  return (
    <article className="rounded-xl border border-amber-200 bg-amber-50/50 p-4 shadow-sm">
      <div className="flex flex-wrap items-start justify-between gap-2">
        <div>
          <h3 className="font-semibold text-[#26251e]">{spike.merchant ?? 'Transaction'}</h3>
          <p className="text-xs text-[#26251e]/50">{spike.date}</p>
        </div>
        <span className="text-lg font-semibold text-[#26251e]">${spike.amount.toFixed(2)}</span>
      </div>
      <p className="mt-2 text-sm text-[#26251e]/80">{spike.detail}</p>
      {spike.category ? (
        <p className="mt-1 text-xs text-[#26251e]/50">Category: {spike.category.replace(/_/g, ' ')}</p>
      ) : null}
    </article>
  )
}
