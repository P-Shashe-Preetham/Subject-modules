import { useState } from 'react';

const MOCK_FLIGHTS = [
  { id: '1', flightNumber: 'AI-101', source: 'New York', destination: 'London', date: '2026-06-20', time: '10:00 AM', price: 500 },
  { id: '2', flightNumber: 'BA-202', source: 'New York', destination: 'London', date: '2026-06-20', time: '2:00 PM', price: 600 },
  { id: '3', flightNumber: 'LH-303', source: 'Paris', destination: 'Tokyo', date: '2026-06-21', time: '8:00 AM', price: 800 }
];

function FlightSearch({ onSelectFlight }) {
  const [source, setSource] = useState('');
  const [destination, setDestination] = useState('');
  const [date, setDate] = useState('');
  const [error, setError] = useState('');
  const [searchedFlights, setSearchedFlights] = useState([]);
  const [hasSearched, setHasSearched] = useState(false);

  const handleSearch = (e) => {
    e.preventDefault();
    if (!source || !destination || !date) {
      setError('Please fill in all fields (Source, Destination, and Date).');
      setSearchedFlights([]);
      setHasSearched(false);
      return;
    }

    setError('');
    const results = MOCK_FLIGHTS.filter(
      (f) =>
        f.source.toLowerCase() === source.toLowerCase() &&
        f.destination.toLowerCase() === destination.toLowerCase() &&
        f.date === date
    );
    setSearchedFlights(results);
    setHasSearched(true);
  };

  return (
    <div>
      <h2>Search Flights</h2>
      <form onSubmit={handleSearch}>
        <div>
          <label htmlFor="source">Source:</label>
          <input
            id="source"
            type="text"
            value={source}
            onChange={(e) => setSource(e.target.value)}
          />
        </div>

        <div>
          <label htmlFor="destination">Destination:</label>
          <input
            id="destination"
            type="text"
            value={destination}
            onChange={(e) => setDestination(e.target.value)}
          />
        </div>

        <div>
          <label htmlFor="date">Date:</label>
          <input
            id="date"
            type="date"
            value={date}
            onChange={(e) => setDate(e.target.value)}
          />
        </div>

        <button type="submit">Search Flights</button>
      </form>

      {error && (
        <div role="alert" style={{ color: 'red', marginTop: '10px' }}>
          {error}
        </div>
      )}

      {hasSearched && (
        <div style={{ marginTop: '20px' }}>
          <h3>Available Flights</h3>
          {searchedFlights.length === 0 ? (
            <p>No flights found.</p>
          ) : (
            <table border="1" cellPadding="5" style={{ width: '100%', borderCollapse: 'collapse' }}>
              <thead>
                <tr>
                  <th>Flight No</th>
                  <th>Route</th>
                  <th>Time</th>
                  <th>Price</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {searchedFlights.map((flight) => (
                  <tr key={flight.id}>
                    <td>{flight.flightNumber}</td>
                    <td>{flight.source} to {flight.destination}</td>
                    <td>{flight.time}</td>
                    <td>${flight.price}</td>
                    <td>
                      <button onClick={() => onSelectFlight(flight)}>Select</button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}
    </div>
  );
}

export default FlightSearch;
