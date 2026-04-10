import { useCallback, useEffect, useState } from 'react'
import { usePlaidLink } from 'react-plaid-link'

import { exchangePublicToken, getLinkToken } from '../services/api'

type Props = {
  onConnected?: () => void
  label?: string
}

/**
 * Fetches a link token from our API and opens Plaid Link to connect a Chase account.
 */
export function PlaidLinkButton({ onConnected, label = 'Connect a Chase card' }: Props) {
  const [linkToken, setLinkToken] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    let cancelled = false
    getLinkToken()
      .then((r) => {
        if (!cancelled) setLinkToken(r.link_token)
      })
      .catch((e: Error) => {
        if (!cancelled) setError(e.message)
      })
    return () => {
      cancelled = true
    }
  }, [])

  const onSuccess = useCallback(
    async (public_token: string) => {
      setBusy(true)
      setError(null)
      try {
        await exchangePublicToken(public_token)
        onConnected?.()
      } catch (e) {
        setError(e instanceof Error ? e.message : 'Exchange failed')
      } finally {
        setBusy(false)
      }
    },
    [onConnected],
  )

  const { open, ready } = usePlaidLink({
    token: linkToken,
    onSuccess,
  })

  const disabled = !linkToken || !ready || busy

  return (
    <div className="flex flex-col gap-2">
      <button
        type="button"
        disabled={disabled}
        onClick={() => open()}
        className="inline-flex items-center justify-center rounded-lg bg-[#f54e00] px-5 py-2.5 text-sm font-semibold text-white shadow hover:bg-[#d94600] disabled:cursor-not-allowed disabled:opacity-50"
      >
        {busy ? 'Connecting…' : label}
      </button>
      {error ? <p className="text-sm text-red-600">{error}</p> : null}
    </div>
  )
}
