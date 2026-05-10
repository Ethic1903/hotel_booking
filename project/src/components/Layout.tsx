import type { ReactNode } from "react";
import type { Page } from "../types";

interface LayoutProps {
  currentPage: Page;
  onNavigate: (page: Page) => void;
  children: ReactNode;
}

export default function Layout({ currentPage, onNavigate, children }: LayoutProps) {
  return (
    <div className="app-shell">
      <header className="app-header">
        <div>
          <h1>HotelBooking</h1>
          <p>Управление бронированиями и номерами</p>
        </div>
        <nav className="app-nav">
          <button
            className={currentPage === "dashboard" ? "active" : ""}
            onClick={() => onNavigate("dashboard")}
          >
            Dashboard
          </button>
          <button
            className={currentPage === "bookings" ? "active" : ""}
            onClick={() => onNavigate("bookings")}
          >
            Бронирования
          </button>
        </nav>
      </header>
      <main className="app-main">{children}</main>
    </div>
  );
}
