import type { BookingStatus } from "../types";

const STATUS_LABELS: Record<BookingStatus, string> = {
  new: "Новая",
  confirmed: "Подтверждена",
  checked_in: "Заселение",
  completed: "Завершена",
  canceled: "Отменена",
};

const STATUS_COLORS: Record<BookingStatus, string> = {
  new: "#2f855a",
  confirmed: "#2b6cb0",
  checked_in: "#805ad5",
  completed: "#1a202c",
  canceled: "#c53030",
};

export default function StatusBadge({ status }: { status: BookingStatus }) {
  return (
    <span className="status-badge" style={{ borderColor: STATUS_COLORS[status], color: STATUS_COLORS[status] }}>
      {STATUS_LABELS[status]}
    </span>
  );
}
