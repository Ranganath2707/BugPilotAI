
import {
  PieChart,
  Pie,
  Cell,
  Tooltip,
  ResponsiveContainer,
} from 'recharts'

function ExecutionChart({ executions }) {
  const data = [
    {
      name: 'Passed',
      value: executions.passed,
      color: '#22c55e',
    },
    {
      name: 'Failed',
      value: executions.failed,
      color: '#ef4444',
    },
    {
      name: 'Errors',
      value: executions.errors,
      color: '#f59e0b',
    },
    {
      name: 'Not Executed',
      value: executions.not_executed,
      color: '#64748b',
    },
  ]

  const chartData = data.filter(
    (item) => item.value > 0
  )

  return (
    <section className="min-w-0 rounded-2xl border border-border bg-panel p-6">

      <h2 className="text-lg font-semibold">
        Execution Results
      </h2>

      <p className="mt-1 text-sm text-text-secondary">
        Overall automation performance
      </p>

      <div className="relative mt-4 h-64">

        {chartData.length > 0 ? (
          <>
            <ResponsiveContainer
              width="100%"
              height="100%"
            >
              <PieChart>
                <Pie
                  data={chartData}
                  dataKey="value"
                  nameKey="name"
                  innerRadius="65%"
                  outerRadius="85%"
                  paddingAngle={3}
                  stroke="none"
                  startAngle={90}
                  endAngle={-270}
                >
                  {chartData.map((item) => (
                    <Cell
                      key={item.name}
                      fill={item.color}
                    />
                  ))}
                </Pie>

                <Tooltip
                  contentStyle={{
                    backgroundColor: '#171525',
                    border: '1px solid #352f49',
                    borderRadius: '12px',
                    color: '#f8fafc',
                  }}
                  itemStyle={{ color: '#f8fafc' }}
                />
              </PieChart>
            </ResponsiveContainer>

            <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center">
              <span className="text-3xl font-bold">
                {Number(
                  executions.pass_percentage
                ).toFixed(2)}%
              </span>

              <span className="mt-1 text-xs text-text-secondary">
                Pass Rate
              </span>
            </div>
          </>
        ) : (
          <div className="flex h-full items-center justify-center text-text-secondary">
            No execution results available
          </div>
        )}

      </div>

      <div className="grid grid-cols-2 gap-4">

        {data.map((item) => (
          <div
            key={item.name}
            className="flex items-center justify-between gap-2 rounded-xl bg-sidebar p-3"
          >
            <div className="flex items-center gap-2">
              <span
                className="h-2.5 w-2.5 shrink-0 rounded-full"
                style={{
                  backgroundColor: item.color,
                }}
              />

              <span className="text-xs text-text-secondary">
                {item.name}
              </span>
            </div>

            <span className="font-semibold">
              {item.value}
            </span>
          </div>
        ))}

      </div>

    </section>
  )
}

export default ExecutionChart
