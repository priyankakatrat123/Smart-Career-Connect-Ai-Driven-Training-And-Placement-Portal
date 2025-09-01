document.addEventListener("DOMContentLoaded", function() {
    var locationData = JSON.parse(document.getElementById("locationData").textContent);
    var ctx1 = document.getElementById('locationChart').getContext('2d');
    new Chart(ctx1, {
        type: 'bar',
        data: {
            labels: locationData.map(d => d.location),
            datasets: [{
                label: 'Hires',
                data: locationData.map(d => d.hires),
                backgroundColor: '#36a2eb',
            }]
        }
    });

    var companyData = JSON.parse(document.getElementById("companyData").textContent);
    var ctx2 = document.getElementById('companyChart').getContext('2d');
    new Chart(ctx2, {
        type: 'bar',
        data: {
            labels: companyData.map(d => d.name),
            datasets: [{
                label: 'Openings',
                data: companyData.map(d => d.openings),
                backgroundColor: '#ff6384',
            }]
        }
    });

    var eligibilityData = JSON.parse(document.getElementById("eligibilityData").textContent);
    var ctx3 = document.getElementById('eligibilityChart').getContext('2d');
    new Chart(ctx3, {
        type: 'pie',
        data: {
            labels: eligibilityData.map(d => d.eligibility),
            datasets: [{
                data: eligibilityData.map(d => d.count),
                backgroundColor: ['#ff6384', '#36a2eb', '#ffce56', '#4bc0c0'],
            }]
        }
    });
});

function toggleSidebar() {
    document.getElementById("sidebar").classList.toggle("show");
}

function showTab(tabId) {
    document.querySelectorAll(".tab").forEach(tab => tab.classList.remove("active"));
    document.getElementById(tabId).classList.add("active");
    document.getElementById("sidebar").classList.remove("show");
}
