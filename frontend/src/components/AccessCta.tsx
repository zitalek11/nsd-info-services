import { useEffect, useState } from "react";
import { api } from "../api/client";
import type { AccessRequestInfo } from "../types";

export function AccessCta({ product }: { product?: string }) {
  const [info, setInfo] = useState<AccessRequestInfo | null>(null);

  useEffect(() => {
    api.access(product).then(setInfo).catch(() => setInfo(null));
  }, [product]);

  if (!info) return null;

  return (
    <div className="panel">
      <h3>Следующий шаг</h3>
      <p className="muted">{info.message}</p>
      <div className="actions" style={{ marginTop: 12 }}>
        {info.configured && info.url ? (
          <a
            className="btn btn-primary"
            href={info.url}
            target="_blank"
            rel="noreferrer"
            onClick={() => api.track("access_request_click", { product })}
          >
            Запросить тестовый доступ
          </a>
        ) : (
          <button className="btn btn-secondary" type="button" disabled>
            Запрос доступа ожидает настройки
          </button>
        )}
        {info.email && (
          <a className="btn btn-secondary" href={`mailto:${info.email}`}>
            {info.email}
          </a>
        )}
      </div>
    </div>
  );
}
