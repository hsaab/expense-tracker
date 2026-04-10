type Props = {
  title: string
  value: string
  hint?: string
  variant?: 'default' | 'accent' | 'warn'
}

export function ExpenseCard({ title, value, hint, variant = 'default' }: Props) {
  const bg =
    variant === 'accent'
      ? 'border-[#f54e00]/40 bg-[#f54e00]/5'
      : variant === 'warn'
        ? 'border-amber-400/50 bg-amber-50'
        : 'border-[#e6e5e0] bg-[#f2f1ed]'
  return (
    <div className={`rounded-xl border px-5 py-4 shadow-sm ${bg}`}>
      <p className="text-sm text-[#26251e]/60">{title}</p>
      <p className="mt-1 text-2xl font-semibold tracking-tight text-[#26251e]">{value}</p>
      {hint ? <p className="mt-2 text-xs text-[#26251e]/50">{hint}</p> : null}
    </div>
  )
}
