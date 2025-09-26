import React, { useState, useEffect } from "react";
import API from "../api";

function Inventory() {
  const [cars, setCars] = useState([]);
  const [message, setMessage] = useState("");

  const fetchInventory = async () => {
    try {
      const res = await API.get("/inventory/all");
      setCars(res.data);
    } catch (err) {
      setMessage("Error fetching inventory");
    }
  };

  useEffect(() => {
    fetchInventory();
  }, []);

  const handleDelete = async (id) => {
    try {
      await API.delete(`/inventory/delete/${id}`);
      setMessage("Car deleted successfully!");
      fetchInventory(); // refresh
    } catch (err) {
      setMessage("Error deleting car");
    }
  };

  return (
    <div style={{ margin: "20px" }}>
      <h2>My Inventory</h2>
      <p>{message}</p>
      {cars.length === 0 && <p>No cars found</p>}
      {cars.map(car => (
        <div key={car.id} style={{ border: "1px solid #ccc", padding: "10px", margin: "10px" }}>
          <p><b>Car ID:</b> {car.id}</p>
          <p><b>KMs Driven:</b> {car.kms_driven}</p>
          <p><b>Scratches:</b> {car.scratches}</p>
          <p><b>Original Paint:</b> {car.original_paint}</p>
          <p><b>Accidents:</b> {car.accidents}</p>
          <p><b>Previous Buyers:</b> {car.prev_buyers}</p>
          <p><b>Registration Place:</b> {car.reg_place}</p>
          <button onClick={() => handleDelete(car.id)}>Delete</button>
        </div>
      ))}
    </div>
  );
}

export default Inventory;
