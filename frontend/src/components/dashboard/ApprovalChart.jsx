
import { motion } from 'motion/react'
import { ShieldCheck } from 'lucide-react'

function ApprovalChart({ testCases }) {
  const total = testCases.total

  const approvalRate = total
    ? (testCases.approved / total) * 100
    : 0

  const items = [
    {
      label: 'Approved',
      value: testCases.approved,
      color: '#22c55e',
    },
    {
      label: 'Pending Review',
      value: testCases.pending,
      color: '#f59e0b',
    },
    {
      label: 'Rejected',
      value: testCases.rejected,
      color: '#ef4444',
    },
  ]

  return (
    <section className="rounded-2xl border border-border bg-panel p-6">

      <div className="flex items-center justify-between">

        <div>
          <h2 className="text-lg font-semibold">
            Test Case Approval
          </h2>

          <p className="mt-1 text-sm text-text-secondary">
            Human review and validation
          </p>
        </div>

        <ShieldCheck
          size={26}
          className="text-brand-light"
        />

      </div>

      <div className="my-7 rounded-xl border border-success/20 bg-success/5 p-5">

        <p className="text-4xl font-bold text-success">
          {total ? `${approvalRate.toFixed(1)}%` : '—'}
        </p>

        <p className="mt-2 text-sm text-text-secondary">
          Overall approval rate
        </p>

      </div>

      <div className="space-y-6">

        {items.map((item) => {
          const percentage = total
            ? (item.value / total) * 100
            : 0

          return (
            <div key={item.label}>

              <div className="mb-2 flex justify-between text-sm">
                <span className="text-text-secondary">
                  {item.label}
                </span>

                <span className="font-semibold">
                  {item.value}
                </span>
              </div>

              <div className="h-2.5 overflow-hidden rounded-full bg-sidebar">

                <motion.div
                  initial={{ width: 0 }}
                  animate={{
                    width: `${percentage}%`,
                  }}
                  transition={{ duration: 0.7 }}
                  className="h-full rounded-full"
                  style={{
                    backgroundColor: item.color,
                  }}
                />

              </div>

            </div>
          )
        })}

      </div>

      <div className="mt-7 grid grid-cols-2 gap-3">

        <div className="rounded-xl bg-sidebar p-4">
          <p className="text-xs text-text-secondary">
            Automation Supported
          </p>

          <p className="mt-2 text-xl font-bold text-brand-light">
            {testCases.automation_supported}
          </p>
        </div>

        <div className="rounded-xl bg-sidebar p-4">
          <p className="text-xs text-text-secondary">
            Manual Only
          </p>

          <p className="mt-2 text-xl font-bold">
            {testCases.manual_only}
          </p>
        </div>

      </div>

    </section>
  )
}

export default ApprovalChart
