import { useState } from 'react';

function BookingForm({ flight, onSubmitBooking, onBack }) {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [age, setAge] = useState('');
  const [gender, setGender] = useState('');
  const [errors, setErrors] = useState({});

  const validate = () => {
    const newErrors = {};
    if (!name.trim()) newErrors.name = 'Name is required';
    if (!email.trim()) {
      newErrors.email = 'Email is required';
    } else if (!/\S+@\S+\.\S+/.test(email)) {
      newErrors.email = 'Invalid email address';
    }
    if (!age) {
      newErrors.age = 'Age is required';
    } else if (isNaN(age) || Number(age) <= 0) {
      newErrors.age = 'Please enter a valid age';
    }
    if (!gender) newErrors.gender = 'Gender is required';

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (validate()) {
      onSubmitBooking({
        name,
        email,
        age: parseInt(age, 10),
        gender
      });
    }
  };

  return (
    <div>
      <h2>Passenger Booking Details</h2>
      <div>
        <h3>Selected Flight Details</h3>
        <p>Flight Number: <span>{flight.flightNumber}</span></p>
        <p>Route: <span>{flight.source} to {flight.destination}</span></p>
        <p>Date & Time: <span>{flight.date} at {flight.time}</span></p>
        <p>Fare: <span>${flight.price}</span></p>
      </div>

      <form onSubmit={handleSubmit} style={{ marginTop: '20px' }}>
        <div>
          <label htmlFor="name">Passenger Name:</label>
          <input
            id="name"
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
          />
          {errors.name && <div style={{ color: 'red' }}>{errors.name}</div>}
        </div>

        <div>
          <label htmlFor="email">Email Address:</label>
          <input
            id="email"
            type="text"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
          />
          {errors.email && <div style={{ color: 'red' }}>{errors.email}</div>}
        </div>

        <div>
          <label htmlFor="age">Age:</label>
          <input
            id="age"
            type="number"
            value={age}
            onChange={(e) => setAge(e.target.value)}
          />
          {errors.age && <div style={{ color: 'red' }}>{errors.age}</div>}
        </div>

        <div>
          <label htmlFor="gender">Gender:</label>
          <select
            id="gender"
            value={gender}
            onChange={(e) => setGender(e.target.value)}
          >
            <option value="">Select Gender</option>
            <option value="Male">Male</option>
            <option value="Female">Female</option>
            <option value="Other">Other</option>
          </select>
          {errors.gender && <div style={{ color: 'red' }}>{errors.gender}</div>}
        </div>

        <div style={{ marginTop: '15px' }}>
          <button type="button" onClick={onBack} style={{ marginRight: '10px' }}>
            Back
          </button>
          <button type="submit">
            Confirm & Book
          </button>
        </div>
      </form>
    </div>
  );
}

export default BookingForm;
