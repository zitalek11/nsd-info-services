import { useEffect, useMemo, useState } from "react";
import { Link, useLocation, useParams, useSearchParams } from "react-router-dom";
import { api } from "../api/client";
import type { ScenarioMeta, ScenarioRunResult } from "../types";
import { DataView } from "../components/DataView";
import { AccessCta } from "../components/AccessCta";
import { StatusPill } from "../components/StatusPill";
import { useSalesMode } from "../hooks/useSalesMode";

const ROUTE_TO_ID: Record<string, string> = {
  "/cki/financial-statements": "cki-financial-statements",
  "/cki/corporate-actions": "cki-corporate-actions",
  "/cki/payment-calendar": "cki-payment-calendar",
  "/cki/issuer-profile": "cki-issuer-profile",
  "/cki/related-parties": "cki-related-parties",
  "/valuation/fair-value": "valuation-fair-value",
  "/valuation/history": "valuation-history",
  "/valuation/api-fields": "valuation-api-fields",
  "/pif/fund-card": "pif-fund-card",
  "/pif/quotes": "pif-quotes",
};

export function ScenarioPage() {
  const location = useLocation();
  const { scenarioSlug } = useParams();
  const [search] = useSearchParams();
  const routeKey = location.pathname;
  const scenarioId = ROUTE_TO_ID[routeKey] || scenarioSlug || "";

  const [meta, setMeta] = useState<ScenarioMeta | null>(null);
  const [params, setParams] = useState<Record<string, string>>({});
  const [result, setResult] = useState<ScenarioRunResult | null>(null);
  const [mode, setMode] = useState<"data" | "api">("data");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const { enabled: sales, step, goStep } = useSalesMode();

  useEffect(() => {
    if (!scenarioId) return;
    api
      .scenario(scenarioId)
      .then((s) => {
        setMeta(s);
        const initial: Record<string, string> = {};
        for (const p of s.params) {
          const fromUrl = search.get(p.name);
          if (fromUrl && p.options.some((o) => o.value === fromUrl)) initial[p.name] = fromUrl;
          else if (p.options[0]) initial[p.name] = p.options[0].value;
        }
        setParams(initial);
        api.track("scenario_open", { scenario_id: scenarioId });
      })
      .catch((e) => setError(e.message));
  }, [scenarioId, search]);

  const shareUrl = useMemo(() => {
    // Клиентская ссылка без служебных параметров режима демонстрации.
    const url = new URL(window.location.href);
    url.searchParams.delete("demo");
    url.searchParams.delete("sales");
    url.searchParams.delete("step");
    Object.entries(params).forEach(([k, v]) => url.searchParams.set(k, v));
    return url.toString();
  }, [params]);

  async function run() {
    if (!meta) return;
    setLoading(true);
    setError(null);
    try {
      const data = await api.run(meta.id, params);
      setResult(data);
      if (data.status === "READY") api.track("scenario_data_shown", { scenario_id: meta.id });
    } catch (e: any) {
      setError(e.message || "Ошибка");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    if (meta && Object.keys(params).length) {
      run();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [meta?.id]);

  if (error && !meta) return <div className="state-box error">{error}</div>;
  if (!meta) return <div className="state-box">Загрузка сценария…</div>;

  const showBlock = (n: number) => !sales || step === n;

  return (
    <div>
      <div className="sales-steps">
        {[
          [1, "Задача клиента"],
          [2, "Какие данные"],
          [3, "Результат"],
          [4, "API"],
          [5, "Тестовый доступ"],
        ].map(([n, label]) => (
          <button key={n as number} type="button" className={step === n ? "active" : ""} onClick={() => goStep(n as number)}>
            {label as string}
          </button>
        ))}
      </div>

      <div className="page-header">
        <div className="accent-bar" />
        <div className="actions" style={{ justifyContent: "space-between" }}>
          <Link className="btn btn-ghost" to={`/${meta.product === "valuation" ? "valuation" : meta.product}`}>
            ← К продукту
          </Link>
          <StatusPill
            status={meta.status}
            demo={result ? result.source_mode !== "LIVE" : true}
          />
        </div>
        <h1>{meta.title}</h1>
        <p className="muted">{meta.description}</p>
      </div>

      {showBlock(1) && (
        <div className="panel">
          <h2>Задача</h2>
          <p>{meta.business_task}</p>
        </div>
      )}

      {showBlock(2) && (
        <div className="panel">
          <h2>Параметры демонстрации</h2>
          <div className="params-row">
            {meta.params.map((p) => (
              <label className="field" key={p.name}>
                {p.label}
                <select
                  value={params[p.name] || ""}
                  onChange={(e) => setParams((prev) => ({ ...prev, [p.name]: e.target.value }))}
                >
                  {p.options.map((o) => (
                    <option key={o.value} value={o.value}>
                      {o.label}
                    </option>
                  ))}
                </select>
              </label>
            ))}
            <button className="btn btn-primary" type="button" onClick={run} disabled={loading}>
              {loading ? "Загрузка…" : "Показать данные"}
            </button>
          </div>
        </div>
      )}

      {(showBlock(3) || showBlock(4)) && (
        <div className="panel">
          <div className="actions" style={{ justifyContent: "space-between", marginBottom: 12 }}>
            <h2 style={{ margin: 0 }}>Результат</h2>
            <div className="tabs">
              <button
                type="button"
                className={mode === "data" ? "active" : ""}
                onClick={() => {
                  setMode("data");
                  if (sales) goStep(3);
                }}
              >
                Данные
              </button>
              <button
                type="button"
                className={mode === "api" ? "active" : ""}
                onClick={() => {
                  setMode("api");
                  api.track("api_view_toggle", { scenario_id: meta.id });
                  if (sales) goStep(4);
                }}
              >
                Как получить через API
              </button>
            </div>
          </div>

          {error && <div className="state-box error">{error}</div>}
          {loading && <div className="state-box">Загрузка данных…</div>}

          {!loading && result && (
            <>
              {result.source_mode === "MOCK" && (
                <div className="notice mock">Пока это демонстрационный пример, не живые данные НРД.</div>
              )}
              {result.status === "NOT_CONFIGURED" && (
                <div className="state-box">
                  {result.message || "Подключение к демо-данным ещё не настроено."}
                </div>
              )}
              {result.status === "UNAVAILABLE" && (
                <div className="state-box error">
                  {result.message || "Сейчас не удалось получить данные. Попробуйте позже."}
                </div>
              )}
              {result.status === "READY" && mode === "data" && showBlock(3) && (
                <>
                  {result.message && <div className="notice">{result.message}</div>}
                  <DataView view={result.view} />
                </>
              )}
              {result.status === "READY" && mode === "api" && showBlock(4) && (
                <div>
                  <p className="muted">
                    {result.api_view.method} {result.api_view.path}
                  </p>
                  <pre className="api-block">{JSON.stringify(result.api_view, null, 2)}</pre>
                  <div className="actions" style={{ marginTop: 12 }}>
                    <a
                      className="btn btn-secondary"
                      href={result.api_view.docs_url}
                      target="_blank"
                      rel="noreferrer"
                      onClick={() => api.track("docs_open", { scenario_id: meta.id })}
                    >
                      Открыть документацию
                    </a>
                  </div>
                </div>
              )}
            </>
          )}
        </div>
      )}

      {showBlock(3) && (
        <div className="panel">
          <h2>Зачем это нужно</h2>
          <div className="value-grid">
            <article>
              <h4>Что это показывает?</h4>
              <p>{meta.value_what}</p>
            </article>
            <article>
              <h4>Для чего это используется?</h4>
              <p>{meta.value_why}</p>
            </article>
            <article>
              <h4>Что может получить система клиента?</h4>
              <p>{meta.value_for_systems}</p>
            </article>
          </div>
        </div>
      )}

      {(showBlock(5) || (!sales && result?.status === "READY")) && (
        <AccessCta product={meta.product} scenario={meta.id} />
      )}

      {!sales && (
        <div className="panel">
          <h3>Ссылка на эту демонстрацию</h3>
          <p className="muted">Можно сохранить или отправить коллеге — откроется тот же сценарий.</p>
          <div className="actions">
            <button
              className="btn btn-secondary"
              type="button"
              onClick={() => {
                navigator.clipboard.writeText(shareUrl);
                api.track("copy_link", { scenario_id: meta.id });
              }}
            >
              Скопировать ссылку
            </button>
            <code style={{ fontSize: 12 }}>{shareUrl}</code>
          </div>
        </div>
      )}
    </div>
  );
}
