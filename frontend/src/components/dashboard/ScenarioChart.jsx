
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  Cell,
} from 'recharts'

function ScenarioChart({ scenarios }) {
  const data = Object.entries(
    scenarios.type_distribution || {}
  ).map(([name, value]) => ({
    name,
    value,
    color:
      name === 'Positive'
        ? '#22c55e'
        : '#a855f7',
  }))

  return (
    <section className="min-w-0 rounded-2xl border border-border bg-panel p-6">

      <h2 className="text-lg font-semibold">
        Test Scenario Distribution
      </h2>

      <p className="mt-1 text-sm text-text-secondary">
        AI-generated testing scenarios
      </p>

      <div className="mt-6 h-64">

        {data.length > 0 ? (
          <ResponsiveContainer
            width="100%"
            height="100%"
          >
            <BarChart data={data}>

              <CartesianGrid
                stroke="#352f49"
                strokeDasharray="3 3"
                vertical={false}
              />

              <XAxis
                dataKey="name"
                stroke="#a5a1b5"
                tickLine={false}
                axisLine={false}
              />

              <YAxis
                allowDecimals={false}
                stroke="#a5a1b5"
                tickLine={false}
                axisLine={false}
              />

              <Tooltip
                cursor={{ fill: '#352f4930' }}
                contentStyle={{
                  backgroundColor: '#171525',
                  border: '1px solid #352f49',
                  borderRadius: '10px',
                }}
                itemStyle={{ color: '#f8fafc' }}
              />

              <Bar
                dataKey="value"
                name="Scenarios"
                radius={[8, 8, 0, 0]}
                maxBarSize={75}
              >
                {data.map((item) => (
                  <Cell
                    key={item.name}
                    fill={item.color}
                  />
                ))}
              </Bar>

            </BarChart>
          </ResponsiveContainer>
        ) : (
          <div className="flex h-full items-center justify-center text-text-secondary">
            No scenarios available
          </div>
        )}

      </div>

    </section>
  )
}

export default ScenarioChart
