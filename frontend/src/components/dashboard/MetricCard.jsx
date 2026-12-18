
import { motion } from 'motion/react'

function MetricCard({
  title,
  value,
  description,
  icon: Icon,
  color = '#c084fc',
  index = 0,
}) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 15 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{
        duration: 0.35,
        delay: index * 0.05,
      }}
      whileHover={{ y: -3 }}
      className="relative overflow-hidden rounded-2xl border border-border bg-panel p-5 transition-colors hover:border-brand/50"
    >
      <div
        className="absolute right-0 top-0 h-28 w-28 rounded-full blur-3xl"
        style={{ backgroundColor: `${color}15` }}
      />

      <div className="relative flex items-center justify-between gap-3">

        <p className="text-sm font-medium text-text-secondary">
          {title}
        </p>

        <div
          className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl"
          style={{
            color,
            backgroundColor: `${color}18`,
          }}
        >
          <Icon size={22} />
        </div>

      </div>

      <h2 className="relative mt-4 text-3xl font-bold tracking-tight">
        {value ?? '—'}
      </h2>

      <p className="relative mt-2 text-xs text-text-secondary">
        {description}
      </p>

    </motion.div>
  )
}

export default MetricCard
