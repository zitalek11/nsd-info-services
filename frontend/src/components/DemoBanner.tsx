import { useEffect, useState } from "react";

type Health = {
  mock_allowed: boolean;
  products: Record<string, { configured: boolean }>;
};

/**
 * Site-wide honesty banner when live demo APIs are not configured.
 * Shown only if every product lacks configured credentials.
 */
export function DemoBanner() {
  const [show, setShow] = useState(false);

  useEffect(() => {
    fetch("/api/health")
      .then((r) => r.json())
      .then((h: Health) => {
        const products = Object.values(h.products || {});
        const anyLive = products.some((p) => p.configured);
        setShow(!anyLive);
      })
      .catch(() => setShow(false));
  }, []);

  if (!show) return null;

  return (
    <div className="site-demo-banner" role="status">
      <div className="container">
        На витрине сейчас демонстрационные примеры — чтобы показать, как выглядят данные. Это не
        актуальная выгрузка из рабочих API НРД.
      </div>
    </div>
  );
}
