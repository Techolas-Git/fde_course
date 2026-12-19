// TS exercise 3: fix the type errors. Run  npx tsc --noEmit  to see them.
interface Booking {
  id: number;
  guest: string;
  nights: number;
  ratePerNight: number;
  paid: boolean;
}

const bookings: Booking[] = [
  { id: 1, guest: "Fathima", nights: 2, ratePerNight: 2500, paid: true },
  { id: 2, guest: "Joseph", nights: "3", ratePerNight: 1800, paid: false },
  { id: 3, guest: "Lakshmi", nights: 1, ratePerNight: 3200, paid: "no" },
];

function bill(b: Booking): number {
  return b.nights * b.ratePerNight;
}

function unpaidGuests(list: Booking[]): string[] {
  return list.filter((b) => !b.paid).map((b) => b.name);
}

const first: Booking = bookings.find((b) => b.id === 1);
console.log(bill(first), unpaidGuests(bookings));
