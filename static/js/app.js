let downtimeChart = null;

document.addEventListener('DOMContentLoaded', () => {
    initApp();
});

async function initApp() {
    await loadMonitors();
    attachEventListeners();
    fetchData();
}

async function loadMonitors() {
    const selector = document.getElementById('host-select');
    try {
        const response = await fetch('/api/monitors');
        const monitors = await response.json();

        monitors.forEach(monitor => {
            const option = document.createElement('option');
            option.value = monitor.id;
            option.textContent = monitor.name;
            selector.appendChild(option);
        });
    } catch (error) {
        console.error('Error loading monitors:', error);
    }
}

function attachEventListeners() {
    document.getElementById('host-select').addEventListener('change', fetchData);
    document.getElementById('timeframe-select').addEventListener('change', fetchData);
    document.getElementById('export-btn').addEventListener('click', exportCSV);
}

async function fetchData() {
    const monitorId = document.getElementById('host-select').value;
    const days = document.getElementById('timeframe-select').value;

    updateTitle(monitorId);

    // Build query params
    const params = new URLSearchParams();
    if (monitorId !== 'all') params.append('monitor_id', monitorId);
    params.append('days', days);

    try {
        const [downtimeRes, trendsRes] = await Promise.all([
            fetch(`/api/downtime?${params}`),
            fetch(`/api/trends?${params}`)
        ]);

        const downtime = await downtimeRes.json();
        const trends = await trendsRes.json();

        renderStats(downtime);
        renderTable(downtime);
        renderChart(trends);
    } catch (error) {
        console.error('Error fetching data:', error);
    }
}

function updateTitle(monitorId) {
    const selector = document.getElementById('host-select');
    const title = document.getElementById('view-title');
    const selectedText = selector.options[selector.selectedIndex].text;

    title.textContent = monitorId === 'all' ? 'Dashboard Overview' : `${selectedText} Report`;
}

function renderStats(data) {
    const totalOutages = data.length;
    const totalDurationSeconds = data.reduce((acc, curr) => acc + curr.duration_seconds, 0);

    document.getElementById('stat-total-outages').textContent = totalOutages;

    // Format duration
    if (totalDurationSeconds < 3600) {
        document.getElementById('stat-total-duration').textContent = `${Math.floor(totalDurationSeconds / 60)}m`;
    } else {
        const hours = Math.floor(totalDurationSeconds / 3600);
        const minutes = Math.floor((totalDurationSeconds % 3600) / 60);
        document.getElementById('stat-total-duration').textContent = `${hours}h ${minutes}m`;
    }
}

function renderTable(data) {
    const tbody = document.querySelector('#outage-table tbody');
    tbody.innerHTML = '';

    data.forEach(item => {
        const row = document.createElement('tr');
        const durationMin = Math.round(item.duration_seconds / 60);

        row.innerHTML = `
            <td><strong>${item.monitor_name}</strong></td>
            <td>${item.start}</td>
            <td>${item.end || 'Ongoing'}</td>
            <td><span class="duration-tag">${durationMin} min</span></td>
            <td style="color: #94a3b8; font-size: 0.8rem">${item.msg || '-'}</td>
        `;
        tbody.appendChild(row);
    });
}

function renderChart(trends) {
    const ctx = document.getElementById('downtimeChart').getContext('2d');

    if (downtimeChart) {
        downtimeChart.destroy();
    }

    const labels = trends.map(t => t.date);
    const data = trends.map(t => t.duration_minutes);

    const gradient = ctx.createLinearGradient(0, 0, 0, 400);
    gradient.addColorStop(0, 'rgba(59, 130, 246, 0.4)');
    gradient.addColorStop(1, 'rgba(59, 130, 246, 0)');

    downtimeChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Downtime (Minutes)',
                data: data,
                borderColor: '#3b82f6',
                borderWidth: 3,
                backgroundColor: gradient,
                fill: true,
                tension: 0.4,
                pointBackgroundColor: '#3b82f6',
                pointBorderColor: '#ffffff',
                pointHoverRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: { color: 'rgba(255, 255, 255, 0.05)' },
                    ticks: { color: '#94a3b8' }
                },
                x: {
                    grid: { display: false },
                    ticks: { color: '#94a3b8' }
                }
            }
        }
    });
}

async function exportCSV() {
    const monitorId = document.getElementById('host-select').value;
    const days = document.getElementById('timeframe-select').value;

    const params = new URLSearchParams();
    if (monitorId !== 'all') params.append('monitor_id', monitorId);
    params.append('days', days);

    const url = `/api/export/csv?${params}`;
    window.location.href = url;
}
