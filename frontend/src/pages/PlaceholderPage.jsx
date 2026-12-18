
import { Construction } from 'lucide-react'
import { motion } from 'motion/react'

function PlaceholderPage({ title }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="space-y-6"
    >
      <h1 className="text-3xl font-bold">
        {title}
      </h1>

      <div className="rounded-2xl border border-border bg-panel p-12 text-center">

        <Construction
          size={48}
          className="mx-auto mb-5 text-brand-light"
        />

        <h2 className="text-xl font-semibold">
          Module Under Development
        </h2>

        <p className="mt-3 text-text-secondary">
          This module will be connected to the
          BugPilot AI backend in the upcoming stages.
        </p>

      </div>
    </motion.div>
  )
}

export default PlaceholderPage
