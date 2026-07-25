import { test, expect } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import FlightBooking from "../components/BookingConfirmation";

test("renders booking button", () => {
  render(<FlightBooking />);
  expect(screen.getByText("Book Ticket")).toBeInTheDocument();
});

test("shows confirmation after booking", () => {
  render(<FlightBooking />);

  fireEvent.click(screen.getByText("Book Ticket"));

  expect(screen.getByText("Ticket Booked Successfully!")).toBeInTheDocument();
});
