import { useEffect, useMemo, useState } from "react";
import {
  createBooking,
  createHotel,
  createRoom,
  deleteBooking,
  fetchBookings,
  fetchHotels,
  fetchRooms,
  updateBooking,
} from "../lib/api";
import type { Booking, BookingInsert, BookingStatus, HotelOption, RoomOption } from "../types";
import StatusBadge from "../components/StatusBadge";

const STATUS_OPTIONS: Array<{ value: BookingStatus | "all"; label: string }> = [
  { value: "all", label: "Все" },
  { value: "new", label: "Новые" },
  { value: "confirmed", label: "Подтвержденные" },
  { value: "checked_in", label: "Заселение" },
  { value: "completed", label: "Завершенные" },
  { value: "canceled", label: "Отмененные" },
];

export default function BookingsList() {
  const [bookings, setBookings] = useState<Booking[]>([]);
  const [count, setCount] = useState(0);
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState<BookingStatus | "all">("all");
  const [hotel, setHotel] = useState("");
  const [room, setRoom] = useState("");
  const [hotels, setHotels] = useState<HotelOption[]>([]);
  const [rooms, setRooms] = useState<RoomOption[]>([]);
  const [modalHotelId, setModalHotelId] = useState("");
  const [formOpen, setFormOpen] = useState(false);
  const [editing, setEditing] = useState<Booking | null>(null);
  const [formData, setFormData] = useState<BookingInsert>({
    guest_name: "",
    guest_phone: "",
    guest_email: "",
    room_id: 0,
    status: "new",
    check_in: "",
    check_out: "",
    notes: "",
  });
  const [error, setError] = useState<string | null>(null);

  const pageSize = 10;

  const totalPages = useMemo(() => Math.ceil(count / pageSize), [count, pageSize]);
  const filteredRooms = useMemo(() => {
    if (!hotel) return rooms;
    return rooms.filter((item) => item.hotel_id === Number(hotel));
  }, [rooms, hotel]);
  const modalRooms = useMemo(() => {
    if (!modalHotelId) return rooms;
    return rooms.filter((item) => item.hotel_id === Number(modalHotelId));
  }, [rooms, modalHotelId]);

  useEffect(() => {
    fetchHotels().then(setHotels).catch((err) => setError(err.message));
  }, []);

  useEffect(() => {
    fetchRooms().then(setRooms).catch((err) => setError(err.message));
  }, []);

  useEffect(() => {
    fetchBookings({ status, search, hotel, room, page, pageSize })
      .then((result) => {
        setBookings(result.data);
        setCount(result.count);
        setError(null);
      })
      .catch((err) => setError(err.message));
  }, [status, search, hotel, room, page]);

  const resetForm = () => {
    setFormData({
      guest_name: "",
      guest_phone: "",
      guest_email: "",
      room_id: 0,
      status: "new",
      check_in: "",
      check_out: "",
      notes: "",
    });
    setEditing(null);
    setModalHotelId("");
  };

  const openCreate = () => {
    resetForm();
    setFormOpen(true);
  };

  const openEdit = (booking: Booking) => {
    const matchedRoom = rooms.find((item) => item.id === booking.room_id);
    setEditing(booking);
    setModalHotelId(matchedRoom ? String(matchedRoom.hotel_id) : "");
    setFormData({
      guest_name: booking.guest_name,
      guest_phone: booking.guest_phone,
      guest_email: booking.guest_email,
      room_id: booking.room_id,
      status: booking.status,
      check_in: booking.check_in,
      check_out: booking.check_out,
      notes: booking.notes,
    });
    setFormOpen(true);
  };

  const submitForm = async () => {
    try {
      const errors: string[] = [];
      if (!formData.guest_name.trim()) errors.push("Укажите имя гостя.");
      if (!formData.room_id) errors.push("Выберите номер для бронирования.");
      if (!formData.check_in) errors.push("Укажите дату заезда.");
      if (!formData.check_out) errors.push("Укажите дату выезда.");
      if (formData.check_in && formData.check_out && formData.check_out < formData.check_in) {
        errors.push("Дата выезда не может быть раньше даты заезда.");
      }
      if (errors.length) {
        setError(errors.join(" "));
        return;
      }
      if (editing) {
        await updateBooking(editing.id, formData);
      } else {
        await createBooking(formData);
      }
      setFormOpen(false);
      resetForm();
      setError(null);
      const result = await fetchBookings({ status, search, hotel, room, page, pageSize });
      setBookings(result.data);
      setCount(result.count);
    } catch (err: any) {
      setError(err.message);
    }
  };

  const removeBooking = async (booking: Booking) => {
    if (!confirm(`Удалить бронирование ${booking.guest_name}?`)) return;
    try {
      await deleteBooking(booking.id);
      const result = await fetchBookings({ status, search, hotel, room, page, pageSize });
      setBookings(result.data);
      setCount(result.count);
    } catch (err: any) {
      setError(err.message);
    }
  };

  const createDemoData = async () => {
    try {
      setError(null);
      const hotelItem = await createHotel("Demo Hotel", "Moscow", "Center");
      const roomItem = await createRoom(hotelItem.id, "101", "standard", 2, 3500);
      const [hotelsList, roomsList] = await Promise.all([fetchHotels(), fetchRooms()]);
      setHotels(hotelsList);
      setRooms(roomsList);
      setModalHotelId(String(hotelItem.id));
      setFormData((prev) => ({ ...prev, room_id: roomItem.id }));
    } catch (err: any) {
      setError(err.message);
    }
  };

  return (
    <section className="bookings">
      <div className="bookings-header">
        <h2>Список бронирований</h2>
        <button onClick={openCreate}>Новое бронирование</button>
      </div>

      {error && <p className="error-text">{error}</p>}

      {!hotels.length && (
        <div className="table-card" style={{ marginBottom: 16 }}>
          <p>Нет отелей и номеров. Для начала можно создать демо-набор.</p>
          <button onClick={createDemoData}>Создать демо-данные</button>
        </div>
      )}

      <div className="filters-row">
        <input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Поиск" />
        <select value={status} onChange={(e) => setStatus(e.target.value as BookingStatus | "all")}>
          {STATUS_OPTIONS.map((item) => (
            <option key={item.value} value={item.value}>
              {item.label}
            </option>
          ))}
        </select>
        <select value={hotel} onChange={(e) => setHotel(e.target.value)}>
          <option value="">Все отели</option>
          {hotels.map((item) => (
            <option key={item.id} value={String(item.id)}>
              {item.name}
            </option>
          ))}
        </select>
        <select value={room} onChange={(e) => setRoom(e.target.value)}>
          <option value="">Все номера</option>
          {filteredRooms.map((item) => (
            <option key={item.id} value={String(item.id)}>
              {item.hotel_name} · {item.number}
            </option>
          ))}
        </select>
      </div>

      <div className="table-card">
        <table>
          <thead>
            <tr>
              <th>Гость</th>
              <th>Отель</th>
              <th>Номер</th>
              <th>Даты</th>
              <th>Статус</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {bookings.map((booking) => (
              <tr key={booking.id}>
                <td>{booking.guest_name}</td>
                <td>{booking.hotel_name}</td>
                <td>{booking.room_number}</td>
                <td>{booking.check_in} → {booking.check_out}</td>
                <td><StatusBadge status={booking.status} /></td>
                <td className="table-actions">
                  <button className="ghost" onClick={() => openEdit(booking)}>Изменить</button>
                  <button className="ghost" onClick={() => removeBooking(booking)}>Удалить</button>
                </td>
              </tr>
            ))}
            {!bookings.length && (
              <tr>
                <td colSpan={6}>Нет данных.</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      <div className="pagination">
        <button disabled={page <= 1} onClick={() => setPage((prev) => prev - 1)}>Назад</button>
        <span>{page} / {Math.max(totalPages, 1)}</span>
        <button disabled={page >= totalPages} onClick={() => setPage((prev) => prev + 1)}>Вперёд</button>
      </div>

      {formOpen && (
        <div className="modal-backdrop">
          <div className="modal-card">
            <h3>{editing ? "Редактирование" : "Новое бронирование"}</h3>
            <div className="modal-grid">
              <input
                placeholder="Имя гостя"
                value={formData.guest_name}
                onChange={(e) => setFormData({ ...formData, guest_name: e.target.value })}
              />
              <input
                placeholder="Телефон"
                value={formData.guest_phone}
                onChange={(e) => setFormData({ ...formData, guest_phone: e.target.value })}
              />
              <input
                placeholder="Email"
                value={formData.guest_email}
                onChange={(e) => setFormData({ ...formData, guest_email: e.target.value })}
              />
              <select
                value={modalHotelId}
                onChange={(e) => {
                  setModalHotelId(e.target.value);
                  setFormData({ ...formData, room_id: 0 });
                }}
              >
                <option value="">Все отели</option>
                {hotels.map((item) => (
                  <option key={item.id} value={String(item.id)}>
                    {item.name}
                  </option>
                ))}
              </select>
              <select
                value={String(formData.room_id || "")}
                onChange={(e) => setFormData({ ...formData, room_id: Number(e.target.value) })}
              >
                <option value="">Выберите номер</option>
                {modalRooms.map((item) => (
                  <option key={item.id} value={item.id}>
                    {item.hotel_name} · {item.number}
                  </option>
                ))}
              </select>
              <input
                type="date"
                value={formData.check_in}
                onChange={(e) => setFormData({ ...formData, check_in: e.target.value })}
              />
              <input
                type="date"
                value={formData.check_out}
                onChange={(e) => setFormData({ ...formData, check_out: e.target.value })}
              />
              <select
                value={formData.status}
                onChange={(e) => setFormData({ ...formData, status: e.target.value as BookingStatus })}
              >
                {STATUS_OPTIONS.filter((item) => item.value !== "all").map((item) => (
                  <option key={item.value} value={item.value}>
                    {item.label}
                  </option>
                ))}
              </select>
              <textarea
                placeholder="Заметки"
                value={formData.notes}
                onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
              />
            </div>
            <div className="modal-actions">
              <button onClick={submitForm}>Сохранить</button>
              <button className="ghost" onClick={() => setFormOpen(false)}>Отмена</button>
            </div>
          </div>
        </div>
      )}
    </section>
  );
}
