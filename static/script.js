document.addEventListener('DOMContentLoaded', () => {

    // ─── Logout Handler ───
    const logoutBtn = document.getElementById('btn-logout');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', () => {
            window.location.href = '/api/logout';
        });
    }

    // ─── Tab Switching with Smooth Transitions ───
    const navButtons = document.querySelectorAll('.nav-btn');
    const tabContents = document.querySelectorAll('.tab-content');

    navButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const targetId = btn.getAttribute('data-tab');
            const currentTab = document.querySelector('.tab-content.active');
            const nextTab = document.getElementById(targetId);

            if (currentTab === nextTab) return;

            // Update nav active state
            navButtons.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            // Animate out current tab, then animate in new tab
            if (currentTab) {
                currentTab.classList.add('exiting');
                currentTab.addEventListener('animationend', function handler() {
                    currentTab.classList.remove('active', 'exiting');
                    currentTab.removeEventListener('animationend', handler);
                    nextTab.classList.add('active');
                }, { once: true });
            } else {
                nextTab.classList.add('active');
            }
        });
    });

    // ─── Mouse-driven 3D Tilt on Glass Panels ───
    const tiltPanels = document.querySelectorAll('[data-depth]');
    const MAX_TILT = 4; // degrees

    tiltPanels.forEach(panel => {
        panel.addEventListener('mousemove', (e) => {
            const rect = panel.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;
            const centerX = rect.width / 2;
            const centerY = rect.height / 2;

            const rotateY = ((x - centerX) / centerX) * MAX_TILT;
            const rotateX = ((centerY - y) / centerY) * MAX_TILT;

            panel.style.transform = `perspective(800px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) translateZ(8px)`;
        });

        panel.addEventListener('mouseleave', () => {
            panel.style.transform = 'perspective(800px) rotateX(0deg) rotateY(0deg) translateZ(0)';
        });
    });

    // ─── Utility: Show Loading ───
    const showLoading = (container) => {
        container.classList.remove('hidden');
        container.innerHTML = '<div style="text-align:center"><div class="loading"></div></div>';
    };

    // ─── Utility: Show Error ───
    const showError = (container, msg) => {
        container.classList.remove('hidden');
        container.innerHTML = `<div class="error-msg"><i data-lucide="alert-circle" style="display:inline-block; vertical-align:middle; width:18px; height:18px;"></i> ${msg}</div>`;
        lucide.createIcons();
    };

    // 1. Available Trains
    document.getElementById('form-available-trains').addEventListener('submit', async (e) => {
        e.preventDefault();
        const from = document.getElementById('trains-from').value.trim();
        const to = document.getElementById('trains-to').value.trim();
        const resultContainer = document.getElementById('trains-result');

        showLoading(resultContainer);

        try {
            const res = await fetch(`/api/trains?from=${from}&to=${to}`);
            const data = await res.json();

            if (!res.ok) throw new Error(data.error || "Failed to fetch trains");

            if (data.trains.length === 0) {
                resultContainer.innerHTML = `<p style="color:var(--text-muted); padding:20px; text-align:center;">No trains found between these stations.</p>`;
                return;
            }

            let html = `
                <div class="table-wrapper">
                    <table>
                        <thead>
                            <tr>
                                <th>Train No.</th>
                                <th>Train Name</th>
                                <th>Source</th>
                                <th>Destination</th>
                                <th>Arr. Time</th>
                                <th>Dep. Time</th>
                                <th>Action</th>
                            </tr>
                        </thead>
                        <tbody>
            `;
            data.trains.forEach((t, i) => {
                html += `
                    <tr style="animation: staggerIn 0.4s var(--smooth) both; animation-delay: ${i * 0.05}s;">
                        <td><strong>${t.Train_No}</strong></td>
                        <td>${t.Train_Name}</td>
                        <td>${t.Source_Station_Name}</td>
                        <td>${t.Destination_Station_Name}</td>
                        <td>${t.Arrival_Time.substring(0, 5)}</td>
                        <td>${t.Departure_Time.substring(0, 5)}</td>
                        <td>
                            <button class="btn-primary" style="padding: 6px 12px; font-size: 13px;" onclick="bookDirectly('${t.Train_No}')">Book</button>
                        </td>
                    </tr>
                `;
            });
            html += `</tbody></table></div>`;
            resultContainer.innerHTML = html;

        } catch (err) {
            showError(resultContainer, err.message);
        }
    });

    // Utility: Auto-fill booking form from search results
    window.bookDirectly = (trainNo) => {
        // Switch to the 'Book Ticket' tab
        document.querySelector('.nav-btn[data-tab="book-ticket"]').click();

        // Populate the train number
        document.getElementById('book-train-no').value = trainNo;

        // Focus the next required field
        document.getElementById('book-name').focus();
    };

    // 2. Check Fares
    document.getElementById('form-check-fares').addEventListener('submit', async (e) => {
        e.preventDefault();
        const from = document.getElementById('fares-from').value.trim();
        const to = document.getElementById('fares-to').value.trim();
        const resultContainer = document.getElementById('fares-result');

        showLoading(resultContainer);

        try {
            const res = await fetch(`/api/fares?from=${from}&to=${to}`);
            const data = await res.json();

            if (!res.ok) throw new Error(data.error || "Failed to fetch fares");

            if (data.fares.length === 0) {
                resultContainer.innerHTML = `<p style="color:var(--text-muted); padding:20px; text-align:center;">No trains found between these stations.</p>`;
                return;
            }

            let html = `
                <div class="table-wrapper">
                    <table>
                        <thead>
                            <tr>
                                <th>Train No.</th>
                                <th>Train Name</th>
                                <th>Distance</th>
                                <th>Sleeper</th>
                                <th>AC-3</th>
                                <th>AC-2</th>
                                <th>AC-1</th>
                            </tr>
                        </thead>
                        <tbody>
            `;
            data.fares.forEach((f, i) => {
                html += `
                    <tr style="animation: staggerIn 0.4s var(--smooth) both; animation-delay: ${i * 0.05}s;">
                        <td><strong>${f.Train_No}</strong></td>
                        <td>${f.Train_Name}</td>
                        <td>${f.Distance} km</td>
                        <td>₹${f.Sleeper}</td>
                        <td>₹${f.Third_AC}</td>
                        <td>₹${f.Second_AC}</td>
                        <td>₹${f.First_AC}</td>
                    </tr>
                `;
            });
            html += `</tbody></table></div>`;
            resultContainer.innerHTML = html;

        } catch (err) {
            showError(resultContainer, err.message);
        }
    });

    // 3. Book Ticket
    document.getElementById('form-book-ticket').addEventListener('submit', async (e) => {
        e.preventDefault();
        const resultContainer = document.getElementById('book-result');

        const payload = {
            train_no: document.getElementById('book-train-no').value,
            name: document.getElementById('book-name').value,
            mobile: document.getElementById('book-mobile').value,
            adhaar: document.getElementById('book-aadhaar').value,
            train_class: document.getElementById('book-class').value
        };

        showLoading(resultContainer);

        try {
            const res = await fetch('/api/book', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            const data = await res.json();

            if (!res.ok) throw new Error(data.error || "Failed to book ticket");

            resultContainer.innerHTML = `
                <div class="success-msg" style="text-align:center;">
                    <i data-lucide="check-circle" style="display:inline-block; vertical-align:middle; width:32px; height:32px; margin-bottom:10px;"></i>
                    <h3>${data.message}</h3>
                    <p style="margin-top:5px; color:var(--text-main);">Your Booking ID is: <strong style="font-size:18px;">${data.booking_id}</strong></p>
                    <p style="font-size:12px; margin-top:5px; opacity:0.8;">Please save this ID for future reference and cancellation.</p>
                </div>
            `;
            lucide.createIcons();
            document.getElementById('form-book-ticket').reset();

        } catch (err) {
            showError(resultContainer, err.message);
        }
    });

    // 4. My Bookings
    document.getElementById('form-my-bookings').addEventListener('submit', async (e) => {
        e.preventDefault();
        const mobile = document.getElementById('my-bookings-mobile').value.trim();
        const resultContainer = document.getElementById('bookings-result');

        showLoading(resultContainer);

        try {
            const res = await fetch(`/api/bookings?mobile=${mobile}`);
            const data = await res.json();

            if (!res.ok) throw new Error(data.error || "Failed to fetch bookings");

            if (data.bookings.length === 0) {
                resultContainer.innerHTML = `<p style="color:var(--text-muted); padding:20px; text-align:center;">No bookings found for this mobile number.</p>`;
                return;
            }

            let html = `
                <div class="table-wrapper">
                    <table>
                        <thead>
                            <tr>
                                <th>Booking ID</th>
                                <th>Train No.</th>
                                <th>Passenger Name</th>
                                <th>Class</th>
                                <th>Date of Booking</th>
                                <th>Status</th>
                            </tr>
                        </thead>
                        <tbody>
            `;
            data.bookings.forEach((b, i) => {
                html += `
                    <tr style="animation: staggerIn 0.4s var(--smooth) both; animation-delay: ${i * 0.05}s;">
                        <td><strong>#${b.Booking_ID}</strong></td>
                        <td>${b.Train_No}</td>
                        <td>${b.Passenger_Name}</td>
                        <td>${b.Class}</td>
                        <td>${b.Date_Of_Booking}</td>
                        <td><span class="status-badge">Confirmed</span></td>
                    </tr>
                `;
            });
            html += `</tbody></table></div>`;
            resultContainer.innerHTML = html;

        } catch (err) {
            showError(resultContainer, err.message);
        }
    });

    // 5. Cancel Booking
    document.getElementById('form-cancel-booking').addEventListener('submit', async (e) => {
        e.preventDefault();
        const bookingId = document.getElementById('cancel-booking-id').value.trim();
        const resultContainer = document.getElementById('cancel-result');

        if (!confirm("Are you sure you want to cancel this booking? This action cannot be undone.")) return;

        showLoading(resultContainer);

        try {
            const res = await fetch('/api/cancel', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ booking_id: bookingId })
            });
            const data = await res.json();

            if (!res.ok) throw new Error(data.error || "Failed to cancel booking");

            resultContainer.innerHTML = `
                <div class="success-msg">
                    <i data-lucide="check-circle" style="display:inline-block; vertical-align:middle; width:18px; height:18px;"></i>
                    ${data.message}
                </div>
            `;
            lucide.createIcons();
            document.getElementById('form-cancel-booking').reset();

        } catch (err) {
            showError(resultContainer, err.message);
        }
    });

    // 6. Track Train
    document.getElementById('form-track-train').addEventListener('submit', async (e) => {
        e.preventDefault();
        const trainNo = document.getElementById('track-train-no').value.trim();
        const resultContainer = document.getElementById('track-result');

        showLoading(resultContainer);

        try {
            const res = await fetch(`/api/track?train_no=${trainNo}`);
            const data = await res.json();

            if (!res.ok) throw new Error(data.error || "Failed to track train");

            const statusClass = data.running_status === 'On Time' ? 'on-time' : 'delayed';
            let html = `
                <div class="track-header">
                    <div class="track-train-info">
                        <h3>${data.train_name}</h3>
                        <span class="track-number">#${data.train_no}</span>
                    </div>
                    <div class="track-meta">
                        <span class="track-route">${data.source} → ${data.destination}</span>
                        <span class="track-badge ${statusClass}">${data.running_status}</span>
                    </div>
                    <div class="track-updated">Last updated: ${data.last_updated}</div>
                </div>
                <div class="timeline">
            `;

            data.stops.forEach((stop, i) => {
                const delayText = stop.delay_minutes > 0
                    ? `<span class="delay-badge">+${stop.delay_minutes} min</span>`
                    : '';
                const platformText = stop.platform
                    ? `<span class="platform-badge">PF ${stop.platform}</span>`
                    : '';
                const currentMarker = stop.status === 'current'
                    ? '<span class="current-marker"><i data-lucide="train" style="width:14px;height:14px;"></i></span>'
                    : '';

                html += `
                    <div class="timeline-stop ${stop.status}" style="animation-delay: ${i * 0.08}s;">
                        <div class="timeline-dot"></div>
                        <div class="timeline-content">
                            <div class="stop-header">
                                <span class="stop-name">${stop.station}</span>
                                ${currentMarker}
                                ${platformText}
                                ${delayText}
                            </div>
                            <div class="stop-times">
                                <span>Arr: ${stop.scheduled_arrival}</span>
                                <span>Dep: ${stop.scheduled_departure}</span>
                            </div>
                        </div>
                    </div>
                `;
            });

            html += `</div>`;
            resultContainer.innerHTML = html;
            lucide.createIcons();

        } catch (err) {
            showError(resultContainer, err.message);
        }
    });

    // 7. Passengers
    document.getElementById('form-passengers').addEventListener('submit', async (e) => {
        e.preventDefault();
        const search = document.getElementById('passenger-search').value.trim();
        const resultContainer = document.getElementById('passengers-result');

        showLoading(resultContainer);

        try {
            const res = await fetch(`/api/passengers?search=${encodeURIComponent(search)}`);
            const data = await res.json();

            if (!res.ok) throw new Error(data.error || "Failed to fetch passengers");

            if (data.passengers.length === 0) {
                resultContainer.innerHTML = `<p style="color:var(--text-muted); padding:20px; text-align:center;">No passengers found.</p>`;
                return;
            }

            let html = `
                <div class="table-wrapper">
                    <table>
                        <thead>
                            <tr>
                                <th>ID</th>
                                <th>Name</th>
                                <th>Age</th>
                                <th>Gender</th>
                                <th>Mobile</th>
                                <th>Aadhaar</th>
                                <th>Email</th>
                            </tr>
                        </thead>
                        <tbody>
            `;
            data.passengers.forEach((p, i) => {
                html += `
                    <tr style="animation: staggerIn 0.4s var(--smooth) both; animation-delay: ${i * 0.05}s;">
                        <td><strong>${p.Passenger_ID}</strong></td>
                        <td>${p.Name}</td>
                        <td>${p.Age || '-'}</td>
                        <td>${p.Gender || '-'}</td>
                        <td>${p.Mobile_No}</td>
                        <td>${p.Aadhaar_No}</td>
                        <td>${p.Email || '-'}</td>
                    </tr>
                `;
            });
            html += `</tbody></table></div>`;
            resultContainer.innerHTML = html;

        } catch (err) {
            showError(resultContainer, err.message);
        }
    });

    // 8. Stations
    document.getElementById('form-stations').addEventListener('submit', async (e) => {
        e.preventDefault();
        const search = document.getElementById('station-search').value.trim();
        const resultContainer = document.getElementById('stations-result');

        showLoading(resultContainer);

        try {
            const res = await fetch(`/api/stations?search=${encodeURIComponent(search)}`);
            const data = await res.json();

            if (!res.ok) throw new Error(data.error || "Failed to fetch stations");

            if (data.stations.length === 0) {
                resultContainer.innerHTML = `<p style="color:var(--text-muted); padding:20px; text-align:center;">No stations found.</p>`;
                return;
            }

            let html = `
                <div class="table-wrapper">
                    <table>
                        <thead>
                            <tr>
                                <th>Code</th>
                                <th>Station Name</th>
                                <th>City</th>
                                <th>State</th>
                            </tr>
                        </thead>
                        <tbody>
            `;
            data.stations.forEach((s, i) => {
                html += `
                    <tr style="animation: staggerIn 0.4s var(--smooth) both; animation-delay: ${i * 0.05}s;">
                        <td><strong>${s.Station_Code}</strong></td>
                        <td>${s.Station_Name}</td>
                        <td>${s.City || '-'}</td>
                        <td>${s.State || '-'}</td>
                    </tr>
                `;
            });
            html += `</tbody></table></div>`;
            resultContainer.innerHTML = html;

        } catch (err) {
            showError(resultContainer, err.message);
        }
    });

    // 9. Seat Availability
    document.getElementById('form-seat-avail').addEventListener('submit', async (e) => {
        e.preventDefault();
        const trainNo = document.getElementById('seat-train-no').value.trim();
        const date = document.getElementById('seat-date').value;
        const resultContainer = document.getElementById('seat-result');

        showLoading(resultContainer);

        try {
            let url = `/api/seat-availability?train_no=${trainNo}`;
            if (date) url += `&date=${date}`;

            const res = await fetch(url);
            const data = await res.json();

            if (!res.ok) throw new Error(data.error || "Failed to fetch availability");

            if (data.availability.length === 0) {
                resultContainer.innerHTML = `<p style="color:var(--text-muted); padding:20px; text-align:center;">No availability data found for this train.</p>`;
                return;
            }

            const trainName = data.availability[0].Train_Name || `Train ${trainNo}`;
            let html = `
                <h3 style="margin-bottom:12px; color:var(--text-main);">${trainName} — #${trainNo}</h3>
                <div class="table-wrapper">
                    <table>
                        <thead>
                            <tr>
                                <th>Travel Date</th>
                                <th>Class</th>
                                <th>Available Seats</th>
                                <th>Waiting List</th>
                                <th>Status</th>
                            </tr>
                        </thead>
                        <tbody>
            `;
            data.availability.forEach((a, i) => {
                const statusBadge = a.Available_Seats > 20
                    ? '<span class="status-badge" style="background:rgba(52,211,153,0.2); color:#34d399;">Available</span>'
                    : a.Available_Seats > 0
                        ? '<span class="status-badge" style="background:rgba(251,191,36,0.2); color:#fbbf24;">Limited</span>'
                        : '<span class="status-badge" style="background:rgba(239,68,68,0.2); color:#ef4444;">Waitlist</span>';

                html += `
                    <tr style="animation: staggerIn 0.4s var(--smooth) both; animation-delay: ${i * 0.05}s;">
                        <td>${a.Travel_Date}</td>
                        <td><strong>${a.Class}</strong></td>
                        <td>${a.Available_Seats}</td>
                        <td>${a.Waiting_List}</td>
                        <td>${statusBadge}</td>
                    </tr>
                `;
            });
            html += `</tbody></table></div>`;
            resultContainer.innerHTML = html;

        } catch (err) {
            showError(resultContainer, err.message);
        }
    });
});
