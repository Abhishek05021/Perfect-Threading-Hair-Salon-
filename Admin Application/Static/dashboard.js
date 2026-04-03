// ============ Live Columbus Time ============
function updateClock() {
  const options = {
    timeZone: 'America/New_York',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: true
  };
  const now = new Date();
  document.getElementById('clock').innerText =
    "Columbus, OH Time: " + now.toLocaleTimeString('en-US', options);
}
setInterval(updateClock, 1000);
updateClock();

// ============ Live Data Refresh (every 10 seconds) ============
async function refreshDashboard() {
  try {
    const response = await axios.get('/api/dashboard-data');
    const data = response.data;

    // Update summary values
    document.getElementById('totalBooked').innerText = data.total_booked;
    document.getElementById('waitingCount').innerText = data.waiting_count;
    document.getElementById('estWait').innerText = `${data.avg_wait_minutes} mins`;

    // Update appointments table
    const tbody = document.getElementById('appointmentBody');
    tbody.innerHTML = '';

    if (data.appointments.length === 0) {
      tbody.innerHTML = `<tr><td colspan="6" class="text-center text-muted">No upcoming appointments</td></tr>`;
    } else {
      data.appointments.forEach((appt, i) => {
        const row = document.createElement('tr');
        row.classList.add('appt-row');

        // Add alternating color gradient
        row.style.backgroundColor = `hsl(${(i * 35) % 360}, 70%, 90%)`;

        row.innerHTML = `
          <td>${appt.FullName}</td>
          <td>${appt.BookingTimeStr}</td>
          <td>${appt.Service_Type}</td>
          <td>${appt.Location}</td>
          <td>${appt.Status}</td>
          <td>${appt.ConfirmationNumber}</td>
        `;
        tbody.appendChild(row);
      });

      // Dynamically scale text size based on number of appointments
      const size = Math.max(12, 18 - data.appointments.length * 0.3);
      document.querySelectorAll("#appointmentsTable td, #appointmentsTable th").forEach(td => {
        td.style.fontSize = `${size}px`;
      });
    }
  } catch (error) {
    console.error('Error refreshing data:', error);
  }
}

// Auto-refresh every 10 seconds
setInterval(refreshDashboard, 10000);
refreshDashboard();

/*
🕓 To change salon hours:
  - Open your Flask backend (Python)
  - Find where you calculate 'avg_wait_minutes'
  - Adjust the hours or logic, e.g.
      open_hour = 10  # 10 AM
      close_hour = 19.5  # 7:30 PM
  - This JS file will automatically refresh from Flask API every 10s.
*/
