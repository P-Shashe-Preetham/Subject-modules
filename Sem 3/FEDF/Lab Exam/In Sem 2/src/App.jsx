import { useState } from 'react';
import FlightSearch from './components/FlightSearch';
import BookingForm from './components/BookingForm';
import BookingConfirmation from './components/BookingConfirmation';

function App() {
  const [step, setStep] = useState('search');
  const [selectedFlight, setSelectedFlight] = useState(null);
  const [passenger, setPassenger] = useState(null);

  const handleSelectFlight = (flight) => {
    setSelectedFlight(flight);
    setStep('form');
  };

  const handleSubmitBooking = (details) => {
    setPassenger(details);
    setStep('confirmation');
  };

  const handleBack = () => {
    setStep('search');
  };

  const handleReset = () => {
    setSelectedFlight(null);
    setPassenger(null);
    setStep('search');
  };

  return (
    <div style={{ padding: '20px', fontFamily: 'sans-serif', maxWidth: '800px', margin: '0 auto' }}>
      <h1>Airline Reservation System</h1>

      {step === 'search' && (
        <FlightSearch onSelectFlight={handleSelectFlight} />
      )}

      {step === 'form' && (
        <BookingForm
          flight={selectedFlight}
          onSubmitBooking={handleSubmitBooking}
          onBack={handleBack}
        />
      )}

      {step === 'confirmation' && (
        <BookingConfirmation
          passenger={passenger}
          flight={selectedFlight}
          onReset={handleReset}
        />
      )}
    </div>
  );
}

export default App;
