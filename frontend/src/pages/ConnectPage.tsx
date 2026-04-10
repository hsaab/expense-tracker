import { useCallback, useEffect, useState } from 'react'

import { PlaidLinkButton } from '../components/PlaidLinkButton'
import { getAccounts, seedDemoData, syncTransactions } from '../services/api'
import type { AccountOut } from '../types/api'

export function ConnectPage() {
  const [accounts, setAccounts] = useState<AccountOut[]>([])
  const [msg, setMsg] = useState<string | null>(null)
  const [syncing, setSyncing] = useState(false)
  const [seeding, setSeeding] = useState(false)

  const load = useCallback(() => {
    getAccounts()
      .then(setAccounts)
      .catch(() => setAccounts([]))
  }, [])

  useEffect(() => {
    load()
  }, [load])

  const onSync = async () => {
    setSyncing(true)
    setMsg(null)
    try {
      const r = await syncTransactions()
      setMsg(`Synced: +${r.added} added, ~${r.modified} updated, −${r.removed} removed.`)
      load()
    } catch (e) {
      setMsg(e instanceof Error ? e.message : 'Sync failed')
    } finally {
      setSyncing(false)
    }
  }

  const onSeedDemo = async () => {
    setSeeding(true)
    setMsg(null)
    try {
      const r = await seedDemoData()
      if (r.status === 'already_seeded') {
        setMsg('Demo data already loaded.')
      } else {
        setMsg(
          `Demo loaded: ${r.accounts} Chase cards, ${r.transactions} transactions, ${r.subscriptions} subscriptions.`,
        )
      }
      load()
    } catch (e) {
      setMsg(e instanceof Error ? e.message : 'Seed failed')
    } finally {
      setSeeding(false)
    }
  }

  return (
    <div className="max-w-xl space-y-8">
      <div>
        <h1 className="text-2xl font-semibold text-[#26251e]">Connect Chase cards</h1>
        <p className="mt-2 text-sm text-[#26251e]/70">
          Connect via Plaid Link (requires Plaid sandbox keys in <code className="rounded bg-[#ebeae5] px-1 text-xs">backend/.env</code>),
          or load demo data to explore the app instantly.
        </p>
      </div>

      <div className="flex flex-wrap gap-3">
        <PlaidLinkButton onConnected={load} />
        <button
          type="button"
          disabled={seeding}
          onClick={onSeedDemo}
          className="inline-flex items-center justify-center rounded-lg border-2 border-[#f54e00] bg-white px-5 py-2.5 text-sm font-semibold text-[#f54e00] shadow hover:bg-[#f54e00]/5 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {seeding ? 'Loading…' : 'Load demo data'}
        </button>
      </div>

      <div className="flex flex-wrap gap-3">
        <button
          type="button"
          disabled={syncing}
          onClick={onSync}
          className="rounded-lg border border-[#e6e5e0] bg-white px-4 py-2 text-sm font-medium text-[#26251e] shadow-sm hover:bg-[#f2f1ed] disabled:opacity-50"
        >
          {syncing ? 'Syncing…' : 'Sync transactions'}
        </button>
      </div>
      {msg ? <p className="text-sm text-[#26251e]/80">{msg}</p> : null}

      <section>
        <h2 className="text-lg font-semibold text-[#26251e]">Connected accounts</h2>
        {!accounts.length ? (
          <p className="mt-2 text-sm text-[#26251e]/60">No accounts yet. Load demo data or connect via Plaid.</p>
        ) : (
          <ul className="mt-3 space-y-2">
            {accounts.map((a) => (
              <li
                key={a.id}
                className="rounded-lg border border-[#e6e5e0] bg-[#f2f1ed] px-4 py-3 text-sm"
              >
                <span className="font-medium">{a.name ?? 'Account'}</span>
                {a.mask ? <span className="text-[#26251e]/60"> &middot; &bull;&bull;&bull;&bull; {a.mask}</span> : null}
                {a.institution_name ? (
                  <span className="block text-xs text-[#26251e]/50">{a.institution_name}</span>
                ) : null}
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  )
}
