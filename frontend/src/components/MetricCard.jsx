export default function MetricCard({ title, value, icon: Icon, description }) {
  return (
    <article className="glass-panel rounded-2xl p-5 transition hover:border-teal-500/30">
      <div className="mb-5 flex h-11 w-11 items-center justify-center rounded-xl bg-teal-500/10 text-teal-400">
        <Icon size={23} />
      </div>

      <p className="text-sm text-slate-400">{title}</p>

      <h2 className="mt-2 wrap-break-word text-2xl font-bold tracking-tight">
        {value}
      </h2>

      <p className="mt-3 text-xs text-slate-500">{description}</p>
    </article>
  );
}
