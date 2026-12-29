
import {
  PieChart,
  Pie,
  Cell,
  Tooltip,
  ResponsiveContainer,
} from 'recharts'

import { ChartPie } from 'lucide-react'

const COLORS = [
  '#a855f7',
  '#38bdf8',
  '#22c55e',
  '#f59e0b',
  '#ec4899',
  '#818cf8',
  '#14b8a6',
  '#94a3b8',
]

function formatLabel(value) {
  return value
    .replace(/_/g, ' ')
    .replace(/\b\w/g, (letter) =>
      letter.toUpperCase()
    )
}

function ElementDistribution({ elementCounts }) {
  const data = Object.entries(
  elementCounts || {}
)
  .filter(([name]) => name !== 'forms')
  .map(([name, value]) => ({
      name: formatLabel(name),
      value: Number(value),
    }))
    .filter(
      (item) =>
        Number.isFinite(item.value) &&
        item.value > 0
    )

  const total = data.reduce(
    (sum, item) => sum + item.value,
    0
  )

  return (
    <section className="rounded-2xl border border-border bg-panel p-6">

      <div className="flex items-center gap-3">

        <div className="rounded-xl bg-brand/15 p-3 text-brand-light">
          <ChartPie size={24} />
        </div>

        <div>
          <h2 className="text-lg font-semibold">
            Element Distribution
          </h2>

          <p className="mt-1 text-xs text-text-secondary">
            Detected elements grouped by category.
          </p>
        </div>

      </div>

      {data.length === 0 ? (
        <div className="flex min-h-64 items-center justify-center text-sm text-text-secondary">
          No element distribution available.
        </div>
      ) : (
        <>

          <div className="relative mt-5 h-64">

            <ResponsiveContainer
              width="100%"
              height="100%"
            >
              <PieChart>

                <Pie
                  data={data}
                  dataKey="value"
                  nameKey="name"
                  cx="50%"
                  cy="50%"
                  innerRadius={65}
                  outerRadius={95}
                  paddingAngle={4}
                  stroke="none"
                >

                  {data.map((item, index) => (
                    <Cell
                      key={item.name}
                      fill={
                        COLORS[index % COLORS.length]
                      }
                    />
                  ))}

                </Pie>

                <Tooltip
                  contentStyle={{
                    backgroundColor: '#211e30',
                    border: '1px solid #352f49',
                    borderRadius: '12px',
                    color: '#f8fafc',
                  }}
                  itemStyle={{
                    color: '#f8fafc',
                  }}
                />

              </PieChart>
            </ResponsiveContainer>

            <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center">

              <span className="text-3xl font-bold">
                {total}
              </span>

              <span className="text-xs text-text-secondary">
                Elements
              </span>

            </div>

          </div>

          <div className="space-y-3">

            {data.map((item, index) => (
              <div
                key={item.name}
                className="flex items-center gap-3"
              >

                <span
                  className="size-3 shrink-0 rounded-full"
                  style={{
                    backgroundColor:
                      COLORS[index % COLORS.length],
                  }}
                />

                <span className="flex-1 text-sm text-text-secondary">
                  {item.name}
                </span>

                <span className="text-sm font-semibold">
                  {item.value}
                </span>

                <span className="w-14 text-right text-xs text-text-secondary">
                  {((item.value / total) * 100).toFixed(1)}%
                </span>

              </div>
            ))}

          </div>

        </>
      )}

    </section>
  )
}

export default ElementDistribution
