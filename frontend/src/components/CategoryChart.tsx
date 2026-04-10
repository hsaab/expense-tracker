import { Cell, Legend, Pie, PieChart, ResponsiveContainer, Tooltip } from 'recharts'

const COLORS = ['#f54e00', '#26251e', '#8b8680', '#c4c0b8', '#6b6560', '#a39e96', '#d4d0c8']

type Row = { category: string; amount: number; percent: number }

type Props = { data: Row[] }

export function CategoryChart({ data }: Props) {
  if (!data.length) {
    return <p className="text-sm text-[#26251e]/60">No categorized spend in the last 30 days.</p>
  }
  const chartData = data.map((d) => ({
    name: d.category.replace(/_/g, ' '),
    value: d.amount,
    pct: d.percent,
  }))
  return (
    <div className="h-80 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <PieChart>
          <Pie
            data={chartData}
            dataKey="value"
            nameKey="name"
            cx="50%"
            cy="45%"
            innerRadius={50}
            outerRadius={88}
            paddingAngle={2}
            label={({ name, percent }) => `${name} ${(Number(percent) * 100).toFixed(0)}%`}
            labelLine={{ strokeWidth: 1 }}
          >
            {chartData.map((_, i) => (
              <Cell key={i} fill={COLORS[i % COLORS.length]} />
            ))}
          </Pie>
          <Tooltip
            formatter={(value, name) => [`$${Number(value ?? 0).toFixed(2)}`, name]}
            contentStyle={{ borderRadius: 8, border: '1px solid #e6e5e0', fontSize: 13 }}
          />
          <Legend
            verticalAlign="bottom"
            iconType="circle"
            iconSize={8}
            wrapperStyle={{ fontSize: 12 }}
          />
        </PieChart>
      </ResponsiveContainer>
    </div>
  )
}
