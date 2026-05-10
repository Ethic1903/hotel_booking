import { useEffect, useState } from "react";
import { fetchBookings, fetchStats } from "../lib/api";
import type { Booking, Page } from "../types";
import StatusBadge from "../components/StatusBadge";

interface DashboardProps {
  onNavigate: (page: Page) => void;
}

export default function Dashboard({ onNavigate }: DashboardProps) {
  const [stats, setStats] = useState<Record<string, number>>({});
  const [latest, setLatest] = useState<Booking[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([fetchStats(), fetchBookings({ pageSize: 5 })])
      .then(([statsData, listData]) => {
        setStats(statsData);
        setLatest(listData.data);
        setError(null);
      })
      .catch((err) => setError(err.message));
  }, []);

  return (
    <section className="dashboard">
      <div className="dashboard-header">
        <h2>Сводка по бронированиям</h2>
        <button onClick={() => onNavigate("bookings")}>Перейти к списку</button>
      </div>

      {error && <p className="error-text">{error}</p>}

      <div className="stats-grid">
        {[
          ["Всего", stats.total],
          ["Новые", stats.new],
          ["Подтверждены", stats.confirmed],
          ["Заселение", stats.checked_in],
          ["Завершены", stats.completed],
          ["Отменены", stats.canceled],
        ].map(([label, value]) => (
          <div key={label as string} className="stat-card">
            <span>{label}</span>
            <strong>{value ?? 0}</strong>
          </div>
        ))}
      </div>

      <div className="latest-card">
        <h3>Последние бронирования</h3>
        <div className="latest-list">
          {latest.map((item) => (
            <div key={item.id} className="latest-item">
              <div>
                <strong>{item.guest_name}</strong>
                <p>
                  {item.hotel_name} · {item.room_number}
                </p>
              </div>
              <div>
                <StatusBadge status={item.status} />
                <span className="date-range">{item.check_in} → {item.check_out}</span>
              </div>
            </div>
          ))}
          {!latest.length && <p>Нет бронирований.</p>}
        </div>
      </div>
    </section>
  );
}
