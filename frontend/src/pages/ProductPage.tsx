import { useEffect, useState } from "react";
import { Link, Navigate, useParams } from "react-router-dom";
import { api } from "../api/client";
import type { Product, ScenarioMeta } from "../types";
import { StatusPill } from "../components/StatusPill";
import { AccessCta } from "../components/AccessCta";

const ALLOWED = new Set(["cki", "valuation", "pif"]);

export function ProductPage() {
  const { productId = "" } = useParams();
  const [product, setProduct] = useState<Product | null>(null);
  const [scenarios, setScenarios] = useState<ScenarioMeta[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!ALLOWED.has(productId)) return;
    setError(null);
    Promise.all([api.product(productId), api.scenarios(productId)])
      .then(([p, s]) => {
        setProduct(p);
        setScenarios(s);
        api.track("product_view", { product: productId });
      })
      .catch((e) => setError(e.message));
  }, [productId]);

  if (!ALLOWED.has(productId)) return <Navigate to="/" replace />;
  if (error) return <div className="state-box error">{error}</div>;
  if (!product) return <div className="state-box">Загрузка…</div>;

  return (
    <div>
      <div className="page-header">
        <div className="accent-bar" />
        <h1>{product.title}</h1>
        <p className="muted">{product.short}</p>
        <div className="chips">
          {product.for_whom.map((x) => (
            <span className="chip" key={x}>
              {x}
            </span>
          ))}
        </div>
      </div>

      <div className="panel">
        <h2>Какие задачи можно решить</h2>
        <ul>
          {product.tasks.map((t) => (
            <li key={t}>{t}</li>
          ))}
        </ul>
      </div>

      <div className="panel">
        <h2>Демонстрационные сценарии</h2>
        <div className="scenario-list">
          {scenarios.map((s) => (
            <div className="scenario-item" key={s.id}>
              <div>
                <strong>{s.title}</strong>
                <div className="muted">{s.business_task}</div>
                <div style={{ marginTop: 8 }}>
                  <StatusPill status={s.status} />
                </div>
              </div>
              <Link
                className="btn btn-secondary"
                to={s.route}
                onClick={() => api.track("scenario_open", { scenario_id: s.id })}
              >
                Открыть
              </Link>
            </div>
          ))}
        </div>
      </div>

      <div className="actions" style={{ marginBottom: 16 }}>
        <a
          className="btn btn-secondary"
          href={product.docs_url}
          target="_blank"
          rel="noreferrer"
          onClick={() => api.track("docs_open", { product: productId })}
        >
          Открыть документацию
        </a>
      </div>

      <AccessCta product={productId} />
    </div>
  );
}
