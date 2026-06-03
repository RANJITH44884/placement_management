// -------------------------------------------------------------
// Placement Management Dashboard - Analytical Charts (Chart.js)
// -------------------------------------------------------------

document.addEventListener('DOMContentLoaded', () => {
    const dataContainer = document.getElementById('chart-data');
    if (!dataContainer) return; // Exit if not on the admin dashboard page

    // Parse datasets safely
    const deptLabels = JSON.parse(dataContainer.dataset.deptLabels || '[]');
    const deptTotal = JSON.parse(dataContainer.dataset.deptTotal || '[]');
    const deptPlaced = JSON.parse(dataContainer.dataset.deptPlaced || '[]');

    const statusLabels = JSON.parse(dataContainer.dataset.statusLabels || '[]');
    const statusData = JSON.parse(dataContainer.dataset.statusData || '[]');

    const jobLabels = JSON.parse(dataContainer.dataset.jobLabels || '[]');
    const jobApps = JSON.parse(dataContainer.dataset.jobApps || '[]');

    // Get color themes dynamically matching CSS settings
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    const textColor = isDark ? '#94a3b8' : '#64748b';
    const gridColor = isDark ? 'rgba(255, 255, 255, 0.05)' : 'rgba(0, 0, 0, 0.05)';

    // Theme responsive chart layout settings
    Chart.defaults.color = textColor;
    Chart.defaults.font.family = "'Outfit', sans-serif";

    // 1. Department Placement Comparison (Bar Chart)
    const barCtx = document.getElementById('deptBarChart');
    if (barCtx) {
        new Chart(barCtx, {
            type: 'bar',
            data: {
                labels: deptLabels.length ? deptLabels : ['CSE', 'IT', 'ECE', 'MECH', 'EEE'],
                datasets: [
                    {
                        label: 'Total Students',
                        data: deptTotal.length ? deptTotal : [80, 60, 75, 50, 45],
                        backgroundColor: 'rgba(99, 102, 241, 0.5)',
                        borderColor: 'rgba(99, 102, 241, 1)',
                        borderWidth: 1,
                        borderRadius: 4
                    },
                    {
                        label: 'Placed Students',
                        data: deptPlaced.length ? deptPlaced : [55, 42, 38, 15, 20],
                        backgroundColor: 'rgba(16, 185, 129, 0.5)',
                        borderColor: 'rgba(16, 185, 129, 1)',
                        borderWidth: 1,
                        borderRadius: 4
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'top' }
                },
                scales: {
                    x: { grid: { color: gridColor } },
                    y: { grid: { color: gridColor }, beginAtZero: true }
                }
            }
        });
    }

    // 2. Application Status Ratios (Pie Chart)
    const pieCtx = document.getElementById('statusPieChart');
    if (pieCtx) {
        // Fallback placeholder data if status counts are blank
        const finalLabels = statusLabels.length ? statusLabels : ['Applied', 'Shortlisted', 'Selected', 'Rejected'];
        const finalData = statusData.length ? statusData : [12, 8, 15, 4];
        
        new Chart(pieCtx, {
            type: 'doughnut',
            data: {
                labels: finalLabels,
                datasets: [{
                    data: finalData,
                    backgroundColor: [
                        'rgba(6, 182, 212, 0.7)',  // Cyan for Applied
                        'rgba(245, 158, 11, 0.7)',  // Orange for Shortlisted
                        'rgba(16, 185, 129, 0.7)',  // Green for Selected
                        'rgba(239, 68, 68, 0.7)'    // Red for Rejected
                    ],
                    borderColor: isDark ? '#151f32' : '#ffffff',
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'right' }
                },
                cutout: '60%'
            }
        });
    }

    // 3. Application Metrics Trend (Line Chart)
    const lineCtx = document.getElementById('appsLineChart');
    if (lineCtx) {
        new Chart(lineCtx, {
            type: 'line',
            data: {
                labels: jobLabels.length ? jobLabels : ['Google', 'TCS', 'Amazon', 'Wipro', 'Meta', 'Infosys'],
                datasets: [{
                    label: 'Applications Received',
                    data: jobApps.length ? jobApps : [10, 24, 15, 30, 18, 45],
                    fill: true,
                    backgroundColor: 'rgba(99, 102, 241, 0.1)',
                    borderColor: 'rgba(99, 102, 241, 1)',
                    borderWidth: 3,
                    tension: 0.4,
                    pointRadius: 4,
                    pointBackgroundColor: 'rgba(99, 102, 241, 1)'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    x: { grid: { color: gridColor } },
                    y: { grid: { color: gridColor }, beginAtZero: true }
                }
            }
        });
    }
});
