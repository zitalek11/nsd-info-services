type Props = {
  status: string;
  /** false = live API; true/undefined for READY = demo fixture path */
  demo?: boolean;
};

export function StatusPill({ status, demo = true }: Props) {
  if (status === "READY") {
    if (demo === false) {
      return <span className="status-pill ready">Живые данные</span>;
    }
    return <span className="status-pill warn">Демо-пример</span>;
  }

  const map: Record<string, { cls: string; label: string }> = {
    NOT_CONFIGURED: { cls: "warn", label: "Пока без данных" },
    UNAVAILABLE: { cls: "bad", label: "Временно недоступно" },
  };
  const item = map[status] || { cls: "", label: status };
  return <span className={`status-pill ${item.cls}`}>{item.label}</span>;
}
