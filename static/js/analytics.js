// Analytics JavaScript functionality

let leadsChart = null;
let dealsChart = null;

function initializeCharts(leadsData, dealsData) {
    // Initialize leads by source chart
    initializeLeadsChart(leadsData);
    
    // Initialize deals by stage chart
    initializeDealsChart(dealsData);
}

function initializeLeadsChart(data) {
    const ctx = document.getElementById('leadsSourceChart').getContext('2d');
    
    // Prepare data
    const labels = data.map(item => item.source);
    const counts = data.map(item => item.count);
    
    // Color palette
    const colors = [
        '#FF6384',
        '#36A2EB',
        '#FFCE56',
        '#4BC0C0',
        '#9966FF',
        '#FF9F40'
    ];
    
    leadsChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: counts,
                backgroundColor: colors.slice(0, labels.length),
                borderWidth: 2,
                borderColor: '#fff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        padding: 20,
                        usePointStyle: true
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const label = context.label || '';
                            const value = context.parsed;
                            const total = context.dataset.data.reduce((a, b) => a + b, 0);
                            const percentage = ((value / total) * 100).toFixed(1);
                            return `${label}: ${value} (${percentage}%)`;
                        }
                    }
                }
            }
        }
    });
}

function initializeDealsChart(data) {
    const ctx = document.getElementById('dealsStageChart').getContext('2d');
    
    // Prepare data
    const labels = data.map(item => item.stage);
    const counts = data.map(item => item.count);
    const values = data.map(item => item.total_value);
    
    dealsChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'Quantidade de Deals',
                    data: counts,
                    backgroundColor: 'rgba(54, 162, 235, 0.6)',
                    borderColor: 'rgba(54, 162, 235, 1)',
                    borderWidth: 1,
                    yAxisID: 'y'
                },
                {
                    label: 'Valor Total (R$)',
                    data: values,
                    type: 'line',
                    backgroundColor: 'rgba(255, 99, 132, 0.2)',
                    borderColor: 'rgba(255, 99, 132, 1)',
                    borderWidth: 2,
                    fill: false,
                    yAxisID: 'y1'
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'top',
                },
                tooltip: {
                    mode: 'index',
                    intersect: false,
                    callbacks: {
                        label: function(context) {
                            let label = context.dataset.label || '';
                            if (label) {
                                label += ': ';
                            }
                            if (context.dataset.label === 'Valor Total (R$)') {
                                label += formatCurrency(context.parsed.y);
                            } else {
                                label += context.parsed.y;
                            }
                            return label;
                        }
                    }
                }
            },
            scales: {
                x: {
                    title: {
                        display: true,
                        text: 'Etapas do Pipeline'
                    }
                },
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    title: {
                        display: true,
                        text: 'Quantidade de Deals'
                    },
                    beginAtZero: true
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    title: {
                        display: true,
                        text: 'Valor Total (R$)'
                    },
                    beginAtZero: true,
                    grid: {
                        drawOnChartArea: false,
                    },
                    ticks: {
                        callback: function(value) {
                            return formatCurrency(value);
                        }
                    }
                }
            },
            interaction: {
                mode: 'index',
                intersect: false,
            }
        }
    });
}

// Utility function to format currency
function formatCurrency(value) {
    return new Intl.NumberFormat('pt-BR', {
        style: 'currency',
        currency: 'BRL'
    }).format(value);
}

// Function to update charts (for future real-time updates)
function updateCharts(newLeadsData, newDealsData) {
    if (leadsChart) {
        leadsChart.data.labels = newLeadsData.map(item => item.source);
        leadsChart.data.datasets[0].data = newLeadsData.map(item => item.count);
        leadsChart.update();
    }
    
    if (dealsChart) {
        dealsChart.data.labels = newDealsData.map(item => item.stage);
        dealsChart.data.datasets[0].data = newDealsData.map(item => item.count);
        dealsChart.data.datasets[1].data = newDealsData.map(item => item.total_value);
        dealsChart.update();
    }
}

// Export chart as image (future feature)
function exportChart(chartId, filename) {
    const chart = chartId === 'leads' ? leadsChart : dealsChart;
    if (chart) {
        const url = chart.toBase64Image();
        const link = document.createElement('a');
        link.download = filename || 'chart.png';
        link.href = url;
        link.click();
    }
}

// Print charts (future feature)
function printCharts() {
    window.print();
}
