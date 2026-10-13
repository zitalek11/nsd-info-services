import { Link, NavLink, Outlet, useLocation } from "react-router-dom";
import { useSalesMode } from "../hooks/useSalesMode";
import { api } from "../api/client";
import { useEffect } from "react";
import { DemoBanner } from "./DemoBanner";

export function Layout() {
  const { enabled, setEnabled } = useSalesMode();
  const location = useLocation();

  useEffect(() => {
    if (location.pathname === "/") api.track("home_view");
  }, [location.pathname]);

  return (
    <div className="app-shell">
      <header className="site-header">
        <div className="container site-header-inner">
          <Link to="/" className="brand">
            <img src="/brand/nsd-logo.svg" alt="НРД" />
            <div className="brand-text">
              <strong>Информационные сервисы НРД</strong>
              <span>Интерактивная демонстрация данных и возможностей</span>
            </div>
          </Link>
          <nav className="nav" aria-label="Основная навигация">
            <NavLink to="/cki" end className={({ isActive }) => (isActive ? "active keep" : "keep")}>
              ЦКИ
            </NavLink>
            <NavLink
              to="/valuation"
              end
              className={({ isActive }) => (isActive ? "active keep" : "keep")}
            >
              Ценовой центр
            </NavLink>
            <NavLink to="/pif" end className={({ isActive }) => (isActive ? "active keep" : "keep")}>
              Агрегатор ПИФ
            </NavLink>
          </nav>
        </div>
      </header>

      {!enabled && <DemoBanner />}

      {enabled && (
        <div className="demo-mode-bar" role="status">
          <div className="container demo-mode-bar-inner">
            <span>Режим для встречи</span>
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => {
                setEnabled(false);
                api.track("sales_mode_off");
              }}
            >
              Закрыть
            </button>
          </div>
        </div>
      )}

      <main>
        <div className="container">
          <Outlet />
        </div>
      </main>
      <footer className="site-footer">
        <div className="container">
          Витрина для знакомства с информационными сервисами НРД. По подключению: datasales@nsd.ru
        </div>
      </footer>
    </div>
  );
}
