/**
 * RPA ROI Calculator — Chart.js Charts
 * Free Version
 */

document.addEventListener('DOMContentLoaded', function() {
    if (typeof projectionData === 'undefined') return;

    const sym = '\u20ac';
    const isDark = document.documentElement.classList.contains('dark');
    const textColor = isDark ? '#d1d5db' : '#374151';
    const gridColor = isDark ? 'rgba(229,231,235,0.1)' : 'rgba(229,231,235,0.5)';

    const months = projectionData.map(p => 'M' + p.month);
    const savings = projectionData.map(p => p.cumulative_savings);
    const costs = projectionData.map(p => p.cumulative_cost);
    const netBenefit = projectionData.map(p => p.net_benefit);

    const ctx1 = document.getElementById('savingsCostChart');
    if (ctx1) {
        new Chart(ctx1.getContext('2d'), {
            type: 'line',
            data: {
                labels: months,
                datasets: [
                    {
                        label: 'Cumulative Savings',
                        data: savings,
                        borderColor: '#10b981',
                        backgroundColor: 'rgba(16, 185, 129, 0.1)',
                        tension: 0.3, fill: true, pointRadius: 0, borderWidth: 2.5,
                    },
                    {
                        label: 'Cumulative Cost',
                        data: costs,
                        borderColor: '#ef4444',
                        backgroundColor: 'rgba(239, 68, 68, 0.1)',
                        tension: 0.3, fill: true, pointRadius: 0, borderWidth: 2.5,
                    },
                ],
            },
            options: {
                responsive: true, maintainAspectRatio: false,
                interaction: { intersect: false, mode: 'index' },
                plugins: {
                    legend: { position: 'top', labels: { color: textColor, usePointStyle: true, pointStyle: 'circle' } },
                    tooltip: { callbacks: { label: (c) => c.dataset.label + ': ' + sym + c.parsed.y.toLocaleString(undefined, { minimumFractionDigits: 2 }) } },
                },
                scales: {
                    x: { ticks: { color: '#9ca3af', maxTicksLimit: 12 }, grid: { display: false } },
                    y: { ticks: { color: '#9ca3af', callback: (v) => sym + v.toLocaleString() }, grid: { color: gridColor } },
                },
            },
        });
    }

    const ctx2 = document.getElementById('netBenefitChart');
    if (ctx2) {
        new Chart(ctx2.getContext('2d'), {
            type: 'bar',
            data: {
                labels: months,
                datasets: [{
                    label: 'Net Benefit',
                    data: netBenefit,
                    backgroundColor: netBenefit.map(v => v >= 0 ? 'rgba(16, 185, 129, 0.7)' : 'rgba(239, 68, 68, 0.7)'),
                    borderColor: netBenefit.map(v => v >= 0 ? '#10b981' : '#ef4444'),
                    borderWidth: 1, borderRadius: 2,
                }],
            },
            options: {
                responsive: true, maintainAspectRatio: false,
                interaction: { intersect: false, mode: 'index' },
                plugins: {
                    legend: { position: 'top', labels: { color: textColor, usePointStyle: true, pointStyle: 'rect' } },
                    tooltip: { callbacks: { label: (c) => 'Net: ' + sym + c.parsed.y.toLocaleString(undefined, { minimumFractionDigits: 2 }) } },
                },
                scales: {
                    x: { ticks: { color: '#9ca3af', maxTicksLimit: 12 }, grid: { display: false } },
                    y: { ticks: { color: '#9ca3af', callback: (v) => sym + v.toLocaleString() }, grid: { color: gridColor } },
                },
            },
        });
    }
});
