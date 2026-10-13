import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api/client";
import type { Product, ServiceCatalogItem } from "../types";

export function HomePage() {
  const [products, setProducts] = useState<Product[]>([]);
  const [catalog, setCatalog] = useState<ServiceCatalogItem[]>([]);

  useEffect(() => {
    api.products().then(setProducts).catch(console.error);
    api.serviceCatalog().then(setCatalog).catch(console.error);
  }, []);

  const grouped = useMemo(() => {
    const map = new Map<string, ServiceCatalogItem[]>();
    for (const item of catalog) {
      const list = map.get(item.group) || [];
      list.push(item);
      map.set(item.group, list);
    }
    return [...map.entries()];
  }, [catalog]);

  return (
    <div>
      <section className="hero">
        <div className="accent-bar" />
        <h1>Информационные сервисы НРД</h1>
        <p>Посмотрите, какие данные доступны и как они помогают решать рабочие задачи</p>
      </section>

      <section className="section-block">
        <h2 className="section-title">Интерактивные демонстрации</h2>
        <p className="muted section-lead">
          Три направления с готовыми сценариями: выберите задачу, посмотрите данные и пример API.
        </p>
        <div className="product-grid">
          {products.map((p) => (
            <article className="product-card" key={p.id}>
              <h2>{p.title}</h2>
              <p>{p.short}</p>
              <ul>
                {p.examples.slice(0, 4).map((e) => (
                  <li key={e}>{e}</li>
                ))}
              </ul>
              <Link
                className="btn btn-primary"
                to={p.route}
                onClick={() => api.track("product_view", { product: p.id })}
              >
                Посмотреть возможности
              </Link>
            </article>
          ))}
        </div>
      </section>

      <section className="section-block">
        <h2 className="section-title">Все информационные сервисы для клиентов</h2>
        <p className="muted section-lead">
          Полный перечень подтверждённых продуктов НРД. Интерактивные демо отмечены отдельно; по
          остальным доступны документация и запрос тестового доступа.
        </p>
        {grouped.map(([group, items]) => (
          <div className="panel" key={group}>
            <h3>{group}</h3>
            <div className="catalog-list">
              {items.map((item) => (
                <div className="catalog-item" key={item.id}>
                  <div>
                    <strong>{item.title}</strong>
                    <p className="muted">{item.description}</p>
                    {item.notes && <p className="catalog-note">{item.notes}</p>}
                  </div>
                  <div className="catalog-actions">
                    <StatusBadge status={item.demo_status} />
                    {item.demo_route ? (
                      <Link className="btn btn-secondary" to={item.demo_route}>
                        Открыть демо
                      </Link>
                    ) : (
                      <a
                        className="btn btn-secondary"
                        href={item.docs_url}
                        target="_blank"
                        rel="noreferrer"
                        onClick={() => api.track("docs_open", { service: item.id })}
                      >
                        Документация
                      </a>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        ))}
        <div className="actions">
          <a
            className="btn btn-primary"
            href="https://nsddata.ru/"
            target="_blank"
            rel="noreferrer"
            onClick={() => api.track("access_request_click", { source: "catalog" })}
          >
            Запросить тестовый доступ
          </a>
        </div>
      </section>
    </div>
  );
}

function StatusBadge({ status }: { status: ServiceCatalogItem["demo_status"] }) {
  const map = {
    interactive: { cls: "ready", label: "Есть демо" },
    listed: { cls: "warn", label: "В каталоге" },
    external: { cls: "", label: "На сайте NSDDATA" },
  } as const;
  const item = map[status];
  return <span className={`status-pill ${item.cls}`}>{item.label}</span>;
}
