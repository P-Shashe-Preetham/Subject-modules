import { useState } from 'react';

function BookingConfirmation({ passenger, flight, onReset }) {
  const [pnrNumber] = useState(() => 'PNR' + Math.floor(100000 + Math.random() * 900000));

  return (
    <div>
      <h2 style={{ color: 'green' }} role="status">
        Booking Successful! Your ticket has been confirmed.
      </h2>
      <p>Thank you for booking with us. Your details are below:</p>

      <table border="1" cellPadding="8" style={{ marginTop: '15px', width: '100%', maxWidth: '600px', borderCollapse: 'collapse' }}>
        <tbody>
          <tr>
            <th colSpan="2" style={{ backgroundColor: '#f2f2f2', textAlign: 'left' }}>
              Booking Summary (PNR: {pnrNumber})
            </th>
          </tr>
          <tr>
            <td colSpan="2"><strong>Flight Information</strong></td>
          </tr>
          <tr>
            <td>Flight Number:</td>
            <td>{flight.flightNumber}</td>
          </tr>
          <tr>
            <td>Route:</td>
            <td>{flight.source} to {flight.destination}</td>
          </tr>
          <tr>
            <td>Date & Time:</td>
            <td>{flight.date} at {flight.time}</td>
          </tr>
          
          <tr>
            <td colSpan="2"><strong>Passenger Details</strong></td>
          </tr>
          <tr>
            <td>Name:</td>
            <td>{passenger.name}</td>
          </tr>
          <tr>
            <td>Email:</td>
            <td>{passenger.email}</td>
          </tr>
          <tr>
            <td>Age:</td>
            <td>{passenger.age}</td>
          </tr>
          <tr>
            <td>Gender:</td>
            <td>{passenger.gender}</td>
          </tr>

          <tr>
            <td colSpan="2"><strong>Payment Summary</strong></td>
          </tr>
          <tr>
            <td><strong>Total Fare:</strong></td>
            <td><strong>${flight.price}</strong></td>
          </tr>
        </tbody>
      </table>

      <div style={{ marginTop: '20px' }}>
        <button onClick={onReset}>
          Book Another Ticket
        </button>
      </div>
    </div>
  );
}

export default BookingConfirmation;
