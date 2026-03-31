const API_URL = "http://127.0.0.1:5000/api";
let currentScore = 0;
let currentRecommendations = [];
let currentUserData = {};

document.addEventListener("DOMContentLoaded", () => {
    // Check Authentication
    if(!localStorage.getItem("token")) {
        window.location.href = "auth.html";
        return;
    }

    // Update username UI
    const userNameElem = document.querySelector(".header h1 .highlight");
    if(userNameElem && localStorage.getItem("username")) {
        userNameElem.innerText = localStorage.getItem("username");
    }

    loadStatistics();
    
    // Forms
    const form = document.getElementById("predictForm");
    if(form) form.addEventListener("submit", handlePredict);
    
    // PDF Button
    const pdfBtn = document.getElementById("generatePdfBtn");
    if(pdfBtn) pdfBtn.addEventListener("click", downloadPDF);

    // Logout
    const logoutBtn = document.getElementById("logoutBtn");
    if(logoutBtn) {
        logoutBtn.addEventListener("click", () => {
            localStorage.removeItem("token");
            localStorage.removeItem("username");
            window.location.href = "auth.html";
        });
    }
});

async function loadStatistics() {
    try {
        const response = await fetch(`${API_URL}/statistics`, {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        if (response.status === 401) {
            localStorage.clear();
            window.location.href = "auth.html";
            return;
        }
        if (!response.ok) throw new Error("Stats not available");
        
        const data = await response.json();
        renderChart(data.dates, data.productivity, data.sleep);
    } catch (e) {
        console.error("Failed to load statistics: ", e);
    }
}

function renderChart(labels, prodData, sleepData) {
    const canvas = document.getElementById('productivityChart');
    if(!canvas) return;
    
    // Destroy previous chart instance if exists to prevent overlapping
    if(window.prodChartInstance) {
        window.prodChartInstance.destroy();
    }
    
    const ctx = canvas.getContext('2d');
    
    if (labels.length === 0) {
        // Fallback for brand new users
        labels = ["No Data"];
        prodData = [0];
    }
    
    // Create gradient
    let gradient = ctx.createLinearGradient(0, 0, 0, 400);
    gradient.addColorStop(0, 'rgba(59, 130, 246, 0.5)');   
    gradient.addColorStop(1, 'rgba(59, 130, 246, 0.0)');

    window.prodChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Productivity Trend',
                data: prodData,
                borderColor: '#3b82f6',
                backgroundColor: gradient,
                borderWidth: 2,
                pointBackgroundColor: '#fff',
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: { grid: { color: 'rgba(255,255,255,0.05)' }, max: 100 },
                x: { grid: { display: false } }
            }
        }
    });
}

async function handlePredict(e) {
    e.preventDefault();
    
    const submitBtn = e.target.querySelector('button');
    submitBtn.innerText = "Analyzing...";
    
    const payload = {
        sleep_hours: parseFloat(document.getElementById('sleep_hours').value),
        work_hours: parseFloat(document.getElementById('work_hours').value),
        screen_time: parseFloat(document.getElementById('screen_time').value),
        exercise_minutes: parseInt(document.getElementById('exercise_minutes').value),
        social_interaction: parseInt(document.getElementById('social_interaction').value)
    };
    
    currentUserData = payload;

    try {
        const response = await fetch(`${API_URL}/predict`, {
            method: 'POST',
            headers: { 
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            },
            body: JSON.stringify(payload)
        });
        
        const res = await response.json();
        
        // Update UI
        document.getElementById('resProd').innerText = `${res.predicted_productivity.toFixed(0)}%`;
        
        const burnoutElem = document.getElementById('resBurnout');
        burnoutElem.innerText = res.burnout_risk === 1 ? 'High' : 'Low';
        burnoutElem.style.color = res.burnout_risk === 1 ? '#ef4444' : '#10b981';
        
        document.getElementById('resExpense').innerText = `₹${res.predicted_expense.toFixed(0)}`;
        
        // Update Score smoothly
        animateScore(document.getElementById('currentLifeScore'), currentScore, res.life_score);
        currentScore = res.life_score;
        currentRecommendations = res.recommendations;
        
        // Update Recommendations Set
        const recList = document.getElementById('recommendationList');
        recList.innerHTML = '';
        res.recommendations.forEach(r => {
            const li = document.createElement('li');
            li.innerHTML = r;
            recList.appendChild(li);
        });
        
        // Reload statistics silently so the new log appears on the chart
        loadStatistics();
        
    } catch (e) {
        alert("Engine Error: Ensure Backend is Running");
        console.error(e);
    } finally {
        submitBtn.innerText = "Run ML Prediction";
    }
}

function animateScore(element, start, end) {
    let current = start;
    const increment = end > start ? 1 : -1;
    const stepTime = Math.abs(Math.floor(1000 / (end - start || 1)));
    
    const timer = setInterval(() => {
        current += increment;
        element.innerText = current;
        if (current == end) {
            clearInterval(timer);
            // Change color dynamically
            element.style.color = end < 50 ? '#ef4444' : (end < 75 ? '#f59e0b' : '#10b981');
        }
    }, stepTime);
}

async function downloadPDF() {
    try {
        const response = await fetch(`${API_URL}/generate_report`, {
            method: 'POST',
            headers: { 
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            },
            body: JSON.stringify({
                user_data: currentUserData,
                life_score: currentScore,
                recommendations: currentRecommendations
            })
        });
        
        if (!response.ok) throw new Error("PDF Gen Failed");
        
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `LPIS_Report_${new Date().toISOString().split('T')[0]}.pdf`;
        document.body.appendChild(a);
        a.click();
        a.remove();
        
    } catch (e) {
        alert("Failed to export PDF.");
        console.error(e);
    }
}
