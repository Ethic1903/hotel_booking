export type BookingStatus = "new" | "confirmed" | "checked_in" | "completed" | "canceled";

export interface Booking {
  id: string;
  guest_name: string;
  guest_phone: string;
  guest_email: string;
  hotel_name: string;
  room_number: string;
  room_id: number;
  status: BookingStatus;
  check_in: string;
  check_out: string;
  notes: string;
  created_at: string;
  updated_at: string;
  completed_at: string | null;
}

export type BookingInsert = Omit<Booking, "id" | "created_at" | "updated_at" | "completed_at" | "hotel_name" | "room_number">;

export interface HotelOption {
  id: number;
  name: string;
  city: string;
  address: string;
}

export interface RoomOption {
  id: number;
  hotel_id: number;
  hotel_name: string;
  number: string;
  room_type: string;
  capacity: number;
  price_per_night: string;
}

export type Page = "dashboard" | "bookings";
