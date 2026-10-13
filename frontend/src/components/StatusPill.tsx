export function StatusPill({ status }: { status: string }) {
  const map: Record<string, { cls: string; label: string }> = {
    READY: { cls: "ready", label: "Готово" },
    NOT_CONFIGURED: { cls: "warn", label: "Не настроено" },
    UNAVAILABLE: { cls: "bad", label: "Недоступно" },
  };
  const item = map[status] || { cls: "", label: status };
  return <span className={`status-pill ${item.cls}`}>{item.label}</span>;
}
