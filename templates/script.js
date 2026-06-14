document.addEventListener("DOMContentLoaded", () => {

    let leads = JSON.parse(localStorage.getItem("leads")) || [];

    const tableBody = document.querySelector("#leadsTable tbody");
    const addLeadBtn = document.getElementById("addLeadBtn");
    const searchInput = document.getElementById("searchInput");

    function renderLeads() {
        if (!tableBody) return;

        tableBody.innerHTML = "";

        if (leads.length === 0) {
            tableBody.innerHTML = `<tr><td colspan="5">No leads available</td></tr>`;
            return;
        }

        leads.forEach((lead, index) => {
            tableBody.innerHTML += `
                <tr>
                    <td>${lead.company}</td>
                    <td>${lead.customer}</td>
                    <td>${lead.email}</td>
                    <td>${lead.status}</td>
                    <td><button onclick="deleteLead(${index})">Delete</button></td>
                </tr>
            `;
        });
    }

    window.deleteLead = function(index) {
        leads.splice(index, 1);
        localStorage.setItem("leads", JSON.stringify(leads));
        renderLeads();
    }

    if (addLeadBtn) {
        addLeadBtn.addEventListener("click", () => {
            const company = prompt("Company Name");
            const customer = prompt("Customer Name");
            const email = prompt("Email");

            leads.push({ company, customer, email, status: "New" });

            localStorage.setItem("leads", JSON.stringify(leads));
            renderLeads();
        });
    }

    if (searchInput) {
        searchInput.addEventListener("keyup", () => {
            const value = searchInput.value.toLowerCase();

            document.querySelectorAll("#leadsTable tbody tr").forEach(row => {
                row.style.display = row.innerText.toLowerCase().includes(value)
                    ? ""
                    : "none";
            });
        });
    }

    renderLeads();
});

const aiInput = document.getElementById("aiInput");
const aiSendBtn = document.getElementById("aiSendBtn");
const aiResponse = document.getElementById("aiResponse");

if (aiSendBtn) {
    aiSendBtn.addEventListener("click", async () => {

        const message = aiInput.value.trim();
        if (!message) return;

        aiResponse.innerHTML = "Thinking...";

        try {
            const response = await fetch("http://localhost:3000/api/chat", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ message })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error);
            }

            aiResponse.innerHTML = data.response;

        } catch (err) {
            aiResponse.innerHTML = "Error: " + err.message;
        }
    });
}