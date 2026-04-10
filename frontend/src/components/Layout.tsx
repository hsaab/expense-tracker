import { Link, Outlet, useLocation } from 'react-router-dom'

const links = [
  { to: '/', label: 'Dashboard' },
  { to: '/connect', label: 'Connect cards' },
  { to: '/subscriptions', label: 'Subscriptions' },
  { to: '/rogue', label: 'Rogue expenses' },
  { to: '/transactions', label: 'Transactions' },
]

export function Layout() {
  const loc = useLocation()
  return (
    <div className="min-h-screen flex flex-col">
      <header className="border-b border-[#e6e5e0] bg-[#f2f1ed] px-6 py-4">
        <div className="max-w-6xl mx-auto flex flex-wrap items-center justify-between gap-4">
          <Link to="/" className="text-lg font-semibold text-[#26251e]">
            Chase Expense Tracker
          </Link>
          <nav className="flex flex-wrap gap-2">
            {links.map(({ to, label }) => (
              <Link
                key={to}
                to={to}
                className={`rounded-md px-3 py-1.5 text-sm font-medium transition-colors ${
                  loc.pathname === to
                    ? 'bg-[#f54e00] text-white'
                    : 'text-[#26251e]/80 hover:bg-[#ebeae5]'
                }`}
              >
                {label}
              </Link>
            ))}
          </nav>
        </div>
      </header>
      <main className="flex-1 max-w-6xl w-full mx-auto px-6 py-8">
        <Outlet />
      </main>
    </div>
  )
}
