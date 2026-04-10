import { useCallback, useEffect, useState } from 'react'

import { getAccounts, getTransactions } from '../services/api'
import type { AccountOut, TransactionOut } from '../types/api'

export function TransactionsPage() {
  const [accounts, setAccounts] = useState<AccountOut[]>([])
  const [rows, setRows] = useState<TransactionOut[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [q, setQ] = useState('')
  const [debouncedQ, setDebouncedQ] = useState('')
  const [accountId, setAccountId] = useState<number | ''>('')
  const [error, setError] = useState<string | null>(null)
  const pageSize = 40

  useEffect(() => {
    const t = setTimeout(() => setDebouncedQ(q), 400)
    return () => clearTimeout(t)
  }, [q])

  const load = useCallback(async () => {
    setError(null)
    try {
      const [accs, tx] = await Promise.all([
        getAccounts(),
        getTransactions({
          page,
          page_size: pageSize,
          q: debouncedQ || undefined,
          account_id: accountId === '' ? undefined : accountId,
        }),
      ])
      setAccounts(accs)
      setRows(tx.items)
      setTotal(tx.total)
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to load')
    }
  }, [page, debouncedQ, accountId])

  useEffect(() => {
    load()
  }, [load])

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-[#26251e]">Transactions</h1>
        <p className="mt-1 text-sm text-[#26251e]/60">All synced activity across connected cards.</p>
      </div>

      <div className="flex flex-wrap gap-3">
        <input
          type="search"
          placeholder="Search merchant or description"
          value={q}
          onChange={(e) => {
            setQ(e.target.value)
            setPage(1)
          }}
          className="min-w-[200px] flex-1 rounded-lg border border-[#e6e5e0] px-3 py-2 text-sm"
        />
        <select
          value={accountId === '' ? '' : String(accountId)}
          onChange={(e) => {
            setAccountId(e.target.value ? Number(e.target.value) : '')
            setPage(1)
          }}
          className="rounded-lg border border-[#e6e5e0] px-3 py-2 text-sm"
        >
          <option value="">All cards</option>
          {accounts.map((a) => (
            <option key={a.id} value={a.id}>
              {a.name ?? 'Card'} {a.mask ? `(•••• ${a.mask})` : ''}
            </option>
          ))}
        </select>
      </div>

      {error ? <p className="text-sm text-red-600">{error}</p> : null}

      <div className="overflow-x-auto rounded-xl border border-[#e6e5e0] bg-white">
        <table className="min-w-full text-left text-sm">
          <thead className="bg-[#f2f1ed] text-[#26251e]/70">
            <tr>
              <th className="px-4 py-3 font-medium">Date</th>
              <th className="px-4 py-3 font-medium">Merchant</th>
              <th className="px-4 py-3 font-medium">Category</th>
              <th className="px-4 py-3 font-medium">Card</th>
              <th className="px-4 py-3 font-medium text-right">Amount</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((t) => (
              <tr key={t.id} className="border-t border-[#ebeae5]">
                <td className="px-4 py-2 whitespace-nowrap">{t.date}</td>
                <td className="px-4 py-2">{t.merchant_name || t.name}</td>
                <td className="px-4 py-2 text-[#26251e]/70">
                  {t.category_primary?.replace(/_/g, ' ') ?? '—'}
                </td>
                <td className="px-4 py-2">•••• {t.account_mask ?? '?'}</td>
                <td className="px-4 py-2 text-right font-medium">${t.amount.toFixed(2)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="flex items-center justify-between text-sm text-[#26251e]/70">
        <span>
          {total === 0 ? 'No rows' : `Showing ${(page - 1) * pageSize + 1}–${Math.min(page * pageSize, total)} of ${total}`}
        </span>
        <div className="flex gap-2">
          <button
            type="button"
            disabled={page <= 1}
            className="rounded border border-[#e6e5e0] px-3 py-1 disabled:opacity-40"
            onClick={() => setPage((p) => Math.max(1, p - 1))}
          >
            Previous
          </button>
          <button
            type="button"
            disabled={page * pageSize >= total}
            className="rounded border border-[#e6e5e0] px-3 py-1 disabled:opacity-40"
            onClick={() => setPage((p) => p + 1)}
          >
            Next
          </button>
        </div>
      </div>
    </div>
  )
}
