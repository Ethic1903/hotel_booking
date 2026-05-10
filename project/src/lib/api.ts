import type { Booking, BookingInsert, BookingStatus, HotelOption, RoomOption } from "../types";

export interface FetchParams {
  status?: BookingStatus | "all";
  search?: string;
  hotel?: string;
  room?: string;
  page?: number;
  pageSize?: number;
}

export interface FetchResult {
  data: Booking[];
  count: number;
}

interface GraphQLResponse<T> {
  data?: T;
  errors?: Array<{ message: string }>;
}

function normalizeBooking(item: Booking): Booking {
  return {
    ...item,
    status: item.status.toLowerCase() as BookingStatus,
  };
}

async function requestGraphQL<T>(query: string, variables?: Record<string, unknown>): Promise<T> {
  const response = await fetch("/graphql", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ query, variables }),
  });

  if (!response.ok) {
    throw new Error(`HTTP ${response.status}`);
  }

  const payload = (await response.json()) as GraphQLResponse<T>;
  if (payload.errors?.length) {
    throw new Error(payload.errors[0].message);
  }
  if (!payload.data) {
    throw new Error("Empty response");
  }
  return payload.data;
}

export async function fetchBookings(params: FetchParams = {}): Promise<FetchResult> {
  const { status = "all", search = "", hotel = "", room = "", page = 1, pageSize = 10 } = params;
  const query = `
    query Bookings($filters: BookingFiltersInput) {
      bookings(filters: $filters) {
        count
        results {
          id
          guest_name
          guest_phone
          guest_email
          hotel_name
          room_number
          room_id
          status
          check_in
          check_out
          notes
          created_at
          updated_at
          completed_at
        }
      }
    }
  `;

  const filters: Record<string, unknown> = {
    page,
    page_size: pageSize,
  };
  if (status !== "all") filters.status = status.toUpperCase();
  if (search.trim()) filters.search = search.trim();
  if (hotel) filters.hotel_id = Number(hotel);
  if (room) filters.room_id = Number(room);

  const data = await requestGraphQL<{ bookings: { count: number; results: Booking[] } }>(query, { filters });
  return {
    data: data.bookings.results.map(normalizeBooking),
    count: data.bookings.count,
  };
}

export async function fetchBookingById(id: string): Promise<Booking | null> {
  const query = `
    query Booking($bookingId: Int!) {
      booking(booking_id: $bookingId) {
        id
        guest_name
        guest_phone
        guest_email
        hotel_name
        room_number
        room_id
        status
        check_in
        check_out
        notes
        created_at
        updated_at
        completed_at
      }
    }
  `;

  const data = await requestGraphQL<{ booking: Booking | null }>(query, { bookingId: Number(id) });
  return data.booking ? normalizeBooking(data.booking) : null;
}

export async function createBooking(payload: BookingInsert): Promise<Booking> {
  const mutation = `
    mutation CreateBooking($payload: BookingInput!) {
      create_booking(payload: $payload) {
        id
        guest_name
        guest_phone
        guest_email
        hotel_name
        room_number
        room_id
        status
        check_in
        check_out
        notes
        created_at
        updated_at
        completed_at
      }
    }
  `;

  const variables = {
    payload: {
      ...payload,
      status: payload.status.toUpperCase(),
    },
  };

  const data = await requestGraphQL<{ create_booking: Booking }>(mutation, variables);
  return normalizeBooking(data.create_booking);
}

export async function updateBooking(id: string, payload: Partial<BookingInsert>): Promise<Booking> {
  const mutation = `
    mutation UpdateBooking($bookingId: Int!, $payload: BookingUpdateInput!) {
      update_booking(booking_id: $bookingId, payload: $payload) {
        id
        guest_name
        guest_phone
        guest_email
        hotel_name
        room_number
        room_id
        status
        check_in
        check_out
        notes
        created_at
        updated_at
        completed_at
      }
    }
  `;

  const variables = {
    bookingId: Number(id),
    payload: {
      ...payload,
      status: payload.status ? payload.status.toUpperCase() : undefined,
    },
  };

  const data = await requestGraphQL<{ update_booking: Booking }>(mutation, variables);
  return normalizeBooking(data.update_booking);
}

export async function deleteBooking(id: string): Promise<void> {
  const mutation = `
    mutation DeleteBooking($bookingId: Int!) {
      delete_booking(booking_id: $bookingId)
    }
  `;

  await requestGraphQL<{ delete_booking: boolean }>(mutation, { bookingId: Number(id) });
}

export async function fetchStats(): Promise<Record<string, number>> {
  const query = `
    query Stats {
      stats {
        total
        new
        confirmed
        checked_in
        completed
        canceled
      }
    }
  `;

  const data = await requestGraphQL<{ stats: Record<string, number> }>(query);
  return data.stats;
}

export async function fetchHotels(): Promise<HotelOption[]> {
  const query = `
    query Hotels {
      hotels {
        id
        name
        city
        address
      }
    }
  `;

  const data = await requestGraphQL<{ hotels: HotelOption[] }>(query);
  return data.hotels;
}

export async function fetchRooms(hotelId?: string): Promise<RoomOption[]> {
  const query = `
    query Rooms($hotelId: Int) {
      rooms(hotel_id: $hotelId) {
        id
        hotel_id
        hotel_name
        number
        room_type
        capacity
        price_per_night
      }
    }
  `;

  const data = await requestGraphQL<{ rooms: RoomOption[] }>(query, {
    hotelId: hotelId ? Number(hotelId) : null,
  });
  return data.rooms;
}

export async function createHotel(name: string, city = "", address = ""): Promise<HotelOption> {
  const mutation = `
    mutation CreateHotel($name: String!, $city: String!, $address: String!) {
      create_hotel(name: $name, city: $city, address: $address) {
        id
        name
        city
        address
      }
    }
  `;

  const data = await requestGraphQL<{ create_hotel: HotelOption }>(mutation, {
    name,
    city,
    address,
  });
  return data.create_hotel;
}

export async function createRoom(
  hotelId: number,
  number: string,
  roomType = "standard",
  capacity = 2,
  pricePerNight = 0
): Promise<RoomOption> {
  const mutation = `
    mutation CreateRoom($hotelId: Int!, $number: String!, $roomType: String!, $capacity: Int!, $price: Float!) {
      create_room(hotel_id: $hotelId, number: $number, room_type: $roomType, capacity: $capacity, price_per_night: $price) {
        id
        hotel_id
        hotel_name
        number
        room_type
        capacity
        price_per_night
      }
    }
  `;

  const data = await requestGraphQL<{ create_room: RoomOption }>(mutation, {
    hotelId,
    number,
    roomType,
    capacity,
    price: pricePerNight,
  });
  return data.create_room;
}
