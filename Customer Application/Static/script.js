document.addEventListener("DOMContentLoaded", function () {
    const hamburger = document.getElementById('hamburger');
    const navLinks = document.getElementById('navLinks');

    if (hamburger && navLinks) {
        hamburger.addEventListener('click', () => {
            navLinks.classList.toggle('active');
        });
    }

    // Start live updates
    fetchCurrentWaitTimes();
    setInterval(fetchCurrentWaitTimes, 30000); // refresh every 30 seconds
});

// -------------------------------
// 💈 Fetch and display live wait times
// -------------------------------
function fetchCurrentWaitTimes() {
    const now = new Date();
    const options = {
        timeZone: 'America/New_York',
        hour: '2-digit',
        minute: '2-digit',
        hour12: false
    };
    const estTimeParts = new Intl.DateTimeFormat('en-US', options).formatToParts(now);

    const hour = parseInt(estTimeParts.find(p => p.type === 'hour').value);
    const minute = parseInt(estTimeParts.find(p => p.type === 'minute').value);

    // Salon hours configuration
    const openHour = 10;   // 10 AM
    const closeHour = 22;  // 10 PM

    const currentMinutes = hour * 60 + minute;
    const openMinutes = openHour * 60;
    const closeMinutes = closeHour * 60;
    const isClosed = currentMinutes < openMinutes || currentMinutes > closeMinutes;

    const locations = ['Downtown', 'Central Park']; // Add or change as needed
    const today = new Date().toISOString().split('T')[0]; // YYYY-MM-DD

    // If salon closed, display "Salon Closed" message
    if (isClosed) {
        locations.forEach(location => {
            const waitId = location === 'Downtown' ? 'wait-downtown' : 'wait-central';
            const levelId = location === 'Downtown' ? 'level-downtown' : 'level-central';

            document.getElementById(waitId).textContent = 'Salon Closed';
            const levelElement = document.getElementById(levelId);
            if (levelElement) {
                levelElement.textContent = '❌ Closed';
                levelElement.className = 'wait-level wait-closed';
            }
        });
        return;
    }

    // Otherwise, fetch live data from Flask
    locations.forEach(location => {
        fetch('/wait_time', {
            method: 'POST',
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
            body: `location=${encodeURIComponent(location)}&date=${encodeURIComponent(today)}`
        })
        .then(response => response.json())
        .then(data => {
            const waitId = location === 'Downtown' ? 'wait-downtown' : 'wait-central';
            const levelId = location === 'Downtown' ? 'level-downtown' : 'level-central';

            const waitEl = document.getElementById(waitId);
            const levelEl = document.getElementById(levelId);

            // Handle salon closed message from server
            if (data.wait_time === 'Salon Closed') {
                waitEl.textContent = 'Salon Closed';
                levelEl.textContent = '❌ Closed';
                levelEl.className = 'wait-level wait-closed';
                return;
            }

            // Extract numeric value from "54 minutes"
            const minutes = parseInt(data.wait_time);

            if (isNaN(minutes)) {
                waitEl.textContent = 'N/A';
                levelEl.textContent = '⚠️ Error';
                levelEl.className = 'wait-level wait-error';
                return;
            }

            waitEl.textContent = `${minutes} minutes`;

            let levelText = '';
            let levelClass = '';

            if (minutes <= 30) {
                levelText = '🟢 Low Wait';
                levelClass = 'wait-low';
            } else if (minutes <= 60) {
                levelText = '🟡 Moderate Wait';
                levelClass = 'wait-medium';
            } else {
                levelText = '🔴 High Wait';
                levelClass = 'wait-high';
            }

            levelEl.textContent = levelText;
            levelEl.className = `wait-level ${levelClass}`;
        })
        .catch(error => {
            console.error('Error fetching wait time:', error);
        });
    });
}

// Redirect to booking form with location pre-filled
function bookAt(location) {
    window.location.href = `/simpleform?location=${encodeURIComponent(location)}`;
}
