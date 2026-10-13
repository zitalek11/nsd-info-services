import { useEffect, useState } from "react";
import { api } from "../api/client";
import type { AccessRequestInfo } from "../types";

/** Official CKI landing (same as leaflets / seminar invite QR). */
export const CKI_LANDING_URL = "https://www.moex.com/tsentr-korporativnoj-informatsii";

const FALLBACK: AccessRequestInfo = {
  mode: "official_link",
  url: CKI_LANDING_URL,
  email: "datasales@nsd.ru",
  configured: true,
  message:
    "Если хотите попробовать на своих данных — перейдите на лендинг ЦКИ и оставьте заявку на тестовый доступ.",
};

function withContext(url: string, product?: string, scenario?: string) {
  try {
    const u = new URL(url);
    u.searchParams.set("utm_source", "nsd_vitrina");
    if (product) u.searchParams.set("utm_content", product);
    if (scenario) u.searchParams.set("utm_campaign", scenario);
    return u.toString();
  } catch {
    return url;
  }
}

export function AccessCta({ product, scenario }: { product?: string; scenario?: string }) {
  const [info, setInfo] = useState<AccessRequestInfo | null>(null);

  useEffect(() => {
    api
      .access(product)
      .then((data) => {
        if (data?.configured && data.url) {
          setInfo({
            ...data,
            url: withContext(data.url, product, scenario),
          });
        } else {
          setInfo({
            ...FALLBACK,
            url: withContext(CKI_LANDING_URL, product, scenario),
            message: product
              ? `${FALLBACK.message} Интересующий продукт: ${product}.`
              : FALLBACK.message,
          });
        }
      })
      .catch(() =>
        setInfo({
          ...FALLBACK,
          url: withContext(CKI_LANDING_URL, product, scenario),
          message: product
            ? `${FALLBACK.message} Интересующий продукт: ${product}.`
            : FALLBACK.message,
        }),
      );
  }, [product, scenario]);

  if (!info) return null;

  return (
    <div className="panel cta-panel">
      <h3>Хотите такие же данные у себя?</h3>
      <p className="muted">{info.message}</p>
      <div className="actions" style={{ marginTop: 12 }}>
        {info.configured && info.url ? (
          <a
            className="btn btn-primary"
            href={info.url}
            target="_blank"
            rel="noreferrer"
            onClick={() => api.track("access_request_click", { product, scenario })}
          >
            Запросить тестовый доступ
          </a>
        ) : (
          <button className="btn btn-secondary" type="button" disabled>
            Заявка временно недоступна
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
