import React, { useState, useEffect } from "react";
import API from "../api";

function AddCar() {
  const [dealerId, setDealerId] = useState(localStorage.getItem("user_id"));
  const [oemModels, setOemModels] = useState([]);
  const [oemId, setOemId] = useState("");
  const [kmsDriven, setKmsDriven] = useState("");
  const [scratches, setScratches] = useState("No");
  const [originalPaint, setOriginalPaint] = useState("Yes");
  const [accidents, setAccidents] = useState(0);
  const [prevBuyers, setPrevBuyers] = useState(0);
  const [regPlace, setRegPlace] = useState("");
  const [message, setMessage] = useState("");

  // Fetch OEM models from backend to show in dropdown
  useEffect(() => {
    API.get("/oem/count") // we can enhance this later to fetch all models
      .then(res => {
        // For demo: create dummy list
        setOemModels([{ id: 1, name: "Honda City 2015" }]);
        setOemId(1);
      });
  }, []);

  const handleAddCar = async (e) => {
    e.preventDefault();
    try {
      await API.post("/inventory/add", {
        dealer_id: dealerId,
        oem_id: oemId,
        kms_driven: kmsDriven,
        scratches,
        original_paint: originalPaint,
        accidents,
        prev_buyers: prevBuyers,
        reg_place: regPlace
      });
      setMessage("Car added successfully!");
      setKmsDriven(""); setRegPlace(""); setAccidents(0); setPrevBuyers(0);
    } catch (err) {
      setMessage("Error adding car");
    }
  };

  return (
    <div style={{ margin: "20px" }}>
      <h2>Add Car to Inventory</h2>
      <form onSubmit={handleAddCar}>
        <label>OEM Model: </label>
        <select value={oemId} onChange={e => setOemId(e.target.value)}>
          {oemModels.map(model => (
            <option key={model.id} value={model.id}>{model.name}</option>
          ))}
        </select><br/><br/>

        <input
          type="number"
          placeholder="KMs Driven"
          value={kmsDriven}
          onChange={e => setKmsDriven(e.target.value)}
          required
        /><br/><br/>

        <label>Scratches: </label>
        <select value={scratches} onChange={e => setScratches(e.target.value)}>
          <option>No</option>
          <option>Yes</option>
        </select><br/><br/>

        <label>Original Paint: </label>
        <select value={originalPaint} onChange={e => setOriginalPaint(e.target.value)}>
          <option>Yes</option>
          <option>No</option>
        </select><br/><br/>

        <input
          type="number"
          placeholder="Number of Accidents"
          value={accidents}
          onChange={e => setAccidents(e.target.value)}
        /><br/><br/>

        <input
          type="number"
          placeholder="Previous Buyers"
          value={prevBuyers}
          onChange={e => setPrevBuyers(e.target.value)}
        /><br/><br/>

        <input
          type="text"
          placeholder="Registration Place"
          value={regPlace}
          onChange={e => setRegPlace(e.target.value)}
          required
        /><br/><br/>

        <button type="submit">Add Car</button>
      </form>
      <p>{message}</p>
    </div>
  );
}

export default AddCar;
