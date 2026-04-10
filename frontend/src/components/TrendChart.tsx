import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

type Point = { month: string; amount: number }

type Props = { data: Point[] }

export function TrendChart({ data }: Props) {
  if (!data.length) {
    return <p className="text-sm text-[#26251e]/60">Not enough history for trends.</p>
  }
  return (
    <div className="h-72 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e6e5e0" />
          <XAxis dataKey="month" tick={{ fontSize: 12 }} stroke="#8b8680" />
          <YAxis
            tick={{ fontSize: 12 }}
            stroke="#8b8680"
            tickFormatter={(v) => `$${v}`}
          />
          <Tooltip
            formatter={(v) => [`$${Number(v ?? 0).toFixed(2)}`, 'Spend']}
            labelFormatter={(l) => `Month ${l}`}
            contentStyle={{ borderRadius: 8, border: '1px solid #e6e5e0' }}
          />
          <Line type="monotone" dataKey="amount" stroke="#f54e00" strokeWidth={2} dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}
