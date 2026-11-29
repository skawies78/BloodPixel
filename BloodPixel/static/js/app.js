const $ = (id) => document.getElementById(id);

function showMessage(id, message, isError = false) {
  const el = $(id);
  el.textContent = message;
  el.classList.toggle("error", isError);
}

async function apiRequest(url, payload) {
  const response = await fetch(url, {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(payload)
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Something went wrong.");
  return data;
}

async function searchDonors() {
  const blood = $("bloodSearch").value;
  const city = $("citySearch").value.trim();
  const params = new URLSearchParams();
  if (blood) params.set("blood", blood);
  if (city) params.set("city", city);

  const results = $("donorResults");
  const count = $("resultCount");
  results.innerHTML = '<div class="empty-state">Searching...</div>';
  try {
    const response = await fetch(`/api/donors?${params.toString()}`);
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Search failed.");
    count.textContent = `${data.donors.length} listing(s)`;
    if (!data.donors.length) {
      results.innerHTML = '<div class="empty-state">No verified listings match your search. Try another city or blood group.</div>';
      return;
    }
    results.innerHTML = data.donors.map(d => `
<article class="donor-card contact-card"
    data-donor-id="${d.donor_id}"
    data-donor-name="${escapeHTML(d.full_name)}"
    style="cursor:pointer;">
            <div>
            <h4>${escapeHTML(d.full_name)}</h4>
            <p>📍 ${escapeHTML(d.area || d.city)}, ${escapeHTML(d.city)}</p>
            <p style="color:#13845b;margin-top:5px">
                ● ${escapeHTML(d.availability)}
            </p>
        </div>

        <span class="blood-tag">
            ${escapeHTML(d.blood_group)}
        </span>

        
    </article>
`).join("");
  } catch (err) {
    count.textContent = "Could not load results";
    results.innerHTML = `<div class="empty-state">${escapeHTML(err.message)} Start the Flask server and check MySQL.</div>`;
  }
}

function escapeHTML(value) {
  return String(value).replace(/[&<>"']/g, ch => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[ch]);
}

$("donorResults").addEventListener("click", (e) => {

    const card = e.target.closest(".contact-card");

    if (!card) return;

    $("contactDonorId").value = card.dataset.donorId;

    $("selectedDonorName").textContent =
        "Contact request for " + card.dataset.donorName;

    $("contactFormContainer").style.display = "block";

    $("contactFormContainer").scrollIntoView({
        behavior: "smooth"
    });

});
$("searchButton").addEventListener("click", searchDonors);
$("citySearch").addEventListener("keydown", e => {
  if (e.key === "Enter") searchDonors();
});

$("donorForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  showMessage("donorMessage", "Submitting...");
  try {
    const data = await apiRequest("/api/donors", {
      name: $("donorName").value.trim(),
      blood_group: $("donorBlood").value,
      city: $("donorCity").value.trim(),
      area: $("donorArea").value.trim(),
      phone: $("donorPhone").value.trim(),
      consent: $("donorConsent").checked
    });
    showMessage("donorMessage", data.message);
    e.target.reset();
  } catch (err) {
    showMessage("donorMessage", err.message, true);
  }
});

$("requestForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  showMessage("requestMessage", "Submitting...");
  try {
    const data = await apiRequest("/api/requests", {
      patient_name: $("patientName").value.trim(),
      blood_group: $("requestBlood").value,
      city: $("requestCity").value.trim(),
      hospital_name: $("hospitalName").value.trim(),
      units: $("units").value,
      urgency: $("urgency").value
    });
    showMessage("requestMessage", data.message);
    e.target.reset();
  } catch (err) {
    showMessage("requestMessage", err.message, true);
  }
});
// Open contact request form
$("donorResults").addEventListener("click", (e) => {

    const button = e.target.closest(".contact-donor-btn");

    if (!button) return;

    $("contactDonorId").value = button.dataset.donorId;
    $("selectedDonorName").textContent =
        "Contact request for " + button.dataset.donorName;

    $("contactFormContainer").style.display = "block";

    $("contactFormContainer").scrollIntoView({
        behavior: "smooth"
    });
});


// Submit contact request
$("contactRequestForm").addEventListener("submit", async (e) => {

    e.preventDefault();

    showMessage("contactMessageStatus", "Sending request...");

    try {

        const data = await apiRequest("/api/contact-requests", {

            donor_id: $("contactDonorId").value,
            requester_name: $("requesterName").value.trim(),
            requester_phone: $("requesterPhone").value.trim(),
            message: $("contactMessage").value.trim()

        });

        showMessage("contactMessageStatus", data.message);

e.target.reset();

setTimeout(() => {
    $("contactFormContainer").style.display = "none";
}, 2000);
    } catch (err) {

        showMessage("contactMessageStatus", err.message, true);

    }

});