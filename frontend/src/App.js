import React, { useEffect, useState } from "react";

function App() {
  const [incidents, setIncidents] = useState([]);
  
  const [rcaData, setRcaData] = useState({
    root_cause: "Software Bug",
    fix: "",
    prevention: ""
  });

  const fetchIncidents = async () => {
    const res = await fetch("http://127.0.0.1:8000/incidents");
    const data = await res.json();
    setIncidents(data);
  };

  useEffect(() => {
    fetchIncidents();
  }, []);

  const handleRcaSubmit = async (incidentId) => {
    await fetch(`http://127.0.0.1:8000/incident/${incidentId}/rca`, {
      method: "POST",
      headers: { 
        "Content-Type": "application/json",
        "X-API-Key": "zeotap-ims-secret-key" // Sends the API key for authorization
      },
      body: JSON.stringify(rcaData)
    });
    setRcaData({ root_cause: "Software Bug", fix: "", prevention: "" });
    fetchIncidents();
  };

  return (
    <div style={{ padding: "20px", fontFamily: "sans-serif" }}>
      <h1>Incident Dashboard 🚨</h1>
      <button onClick={fetchIncidents} style={{ marginBottom: "20px" }}>Refresh Feed</button>

      {incidents.map((incident) => (
        <div key={incident.id} style={{ border: "1px solid #ccc", margin: "10px 0", padding: "15px", borderRadius: "8px" }}>
          <h3 style={{ margin: "0 0 10px 0" }}>{incident.component_id}</h3>
          <p><strong>Error:</strong> {incident.error}</p>
          <p><strong>Status:</strong> {incident.status}</p>
          <p><strong>Opened:</strong> {new Date(incident.created_at + 'Z').toLocaleString()}</p>
          
          {incident.mttr_seconds && (
            <p><strong>MTTR:</strong> {Math.round(incident.mttr_seconds)} seconds</p>
          )}

          {incident.status !== "CLOSED" && incident.status !== "RESOLVED" && (
            <button onClick={async () => {
              await fetch(`http://127.0.0.1:8000/incident/${incident.id}/status?status=RESOLVED`, { method: "PUT" });
              fetchIncidents();
            }}>
              Mark as Resolved
            </button>
          )}

          {incident.status === "RESOLVED" && !incident.rca && (
            <div style={{ marginTop: "15px", padding: "15px", backgroundColor: "#f9f9f9", border: "1px solid #eee" }}>
              <h4>Submit RCA to Close</h4>
              
              <label>Root Cause Category:</label><br/>
              <select 
                value={rcaData.root_cause} 
                onChange={(e) => setRcaData({...rcaData, root_cause: e.target.value})}
                style={{ width: "100%", marginBottom: "10px" }}
              >
                <option value="Software Bug">Software Bug</option>
                <option value="Hardware Failure">Hardware Failure</option>
                <option value="Network Issue">Network Issue</option>
                <option value="Configuration Error">Configuration Error</option>
              </select>

              <label>Fix Applied:</label><br/>
              <textarea 
                value={rcaData.fix}
                onChange={(e) => setRcaData({...rcaData, fix: e.target.value})}
                style={{ width: "100%", marginBottom: "10px" }}
              />

              <label>Prevention Steps:</label><br/>
              <textarea 
                value={rcaData.prevention}
                onChange={(e) => setRcaData({...rcaData, prevention: e.target.value})}
                style={{ width: "100%", marginBottom: "10px" }}
              />

              <button onClick={() => handleRcaSubmit(incident.id)}>Submit RCA & Close</button>
            </div>
          )}

          {incident.rca && (
            <div style={{ marginTop: "10px", padding: "10px", backgroundColor: "#e8f5e9" }}>
              <strong>Root Cause:</strong> {incident.rca.root_cause} <br/>
              <strong>Fix:</strong> {incident.rca.fix}
            </div>
          )}
        </div>
      ))}
    </div>
  );
}

export default App;