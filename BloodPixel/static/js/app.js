document.addEventListener("DOMContentLoaded", () => {

    const $ = (id) => document.getElementById(id);

    function showMessage(id, message, isError = false) {
        const el = $(id);

        if (!el) {
            console.error(`Element not found: ${id}`);
            return;
        }

        el.textContent = message;
        el.classList.toggle("error", isError);
    }

    async function apiRequest(url, payload) {

        const response = await fetch(url, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Something went wrong.");
        }

        return data;
    }

    function escapeHTML(value) {
        return String(value ?? "").replace(/[&<>"']/g, ch => ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        })[ch]);
    }


    // =================================
    // SEARCH DONORS
    // =================================

    async function searchDonors() {

        const blood = $("bloodSearch").value;
        const city = $("citySearch").value.trim();

        const params = new URLSearchParams();

        if (blood) params.set("blood", blood);
        if (city) params.set("city", city);

        const results = $("donorResults");
        const count = $("resultCount");

        results.innerHTML =
            '<div class="empty-state">Searching...</div>';

        try {

            const response = await fetch(
                `/api/donors?${params.toString()}`
            );

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || "Search failed.");
            }

            count.textContent = `${data.donors.length} listing(s)`;

            if (!data.donors.length) {

                results.innerHTML = `
                    <div class="empty-state">
                        No verified listings match your search.
                        Try another city or blood group.
                    </div>
                `;

                return;
            }

            results.innerHTML = data.donors.map(d => `

                <article class="donor-card contact-card"
                    data-donor-id="${d.donor_id}"
                    data-donor-name="${escapeHTML(d.full_name)}"
                    style="cursor:pointer;">

                    <div>

                        <h4>${escapeHTML(d.full_name)}</h4>

                        <p>
                            📍 ${escapeHTML(d.area || d.city)},
                            ${escapeHTML(d.city)}
                        </p>

                        <p style="color:#13845b;margin-top:5px">
                            ● ${escapeHTML(d.availability)}
                        </p>

                    </div>

                    <span class="blood-tag">
                        ${escapeHTML(d.blood_group)}
                    </span>

                </article>

            `).join("");

        } catch (error) {

            console.error("Donor search error:", error);

            count.textContent = "Could not load results";

            results.innerHTML = `
                <div class="empty-state">
                    ${escapeHTML(error.message)}
                </div>
            `;

        }
    }


    // =================================
    // DONOR CARD CLICK
    // =================================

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


    // =================================
    // SEARCH BUTTON
    // =================================

    $("searchButton").addEventListener("click", searchDonors);

    $("citySearch").addEventListener("keydown", (e) => {

        if (e.key === "Enter") {
            e.preventDefault();
            searchDonors();
        }

    });


    // =================================
    // DONOR REGISTRATION WITH PDF
    // =================================

    $("donorForm").addEventListener("submit", async (e) => {

        e.preventDefault();

        console.log("Donor registration form submitted.");

        const reportInput = $("donorReport");
        const report = reportInput.files[0];

        if (!report) {

            showMessage(
                "donorMessage",
                "Please upload your blood report PDF.",
                true
            );

            return;
        }

        if (
            !report.name.toLowerCase().endsWith(".pdf") ||
            (report.type && report.type !== "application/pdf")
        ) {

            showMessage(
                "donorMessage",
                "Only PDF files are allowed.",
                true
            );

            return;
        }

        if (report.size > 5 * 1024 * 1024) {

            showMessage(
                "donorMessage",
                "PDF must not exceed 5 MB.",
                true
            );

            return;
        }

        if (!$("donorConsent").checked) {

            showMessage(
                "donorMessage",
                "Please accept the consent checkbox.",
                true
            );

            return;
        }

        const formData = new FormData();

        formData.append("name", $("donorName").value.trim());
        formData.append("email", $("donorEmail").value.trim());
        formData.append("blood_group", $("donorBlood").value);
        formData.append("city", $("donorCity").value.trim());
        formData.append("area", $("donorArea").value.trim());
        formData.append("phone", $("donorPhone").value.trim());

        formData.append(
            "consent",
            $("donorConsent").checked ? "true" : "false"
        );

        formData.append("blood_report", report);

        const submitButton = e.target.querySelector(
            'button[type="submit"]'
        );

        submitButton.disabled = true;

        showMessage(
            "donorMessage",
            "Uploading your report. Please wait..."
        );

        try {

            console.log("Sending POST request to /api/donors");

            const response = await fetch("/api/donors", {
                method: "POST",
                body: formData
            });

            const data = await response.json();

            console.log("Registration server response:", data);

            if (!response.ok) {

                throw new Error(
                    data.error || "Registration failed."
                );

            }

            showMessage(
                "donorMessage",
                data.message
            );

            e.target.reset();

        } catch (error) {

            console.error("Donor registration error:", error);

            showMessage(
                "donorMessage",
                error.message || "Something went wrong.",
                true
            );

        } finally {

            submitButton.disabled = false;

        }

    });


    // =================================
    // EMERGENCY BLOOD REQUEST
    // =================================

    $("requestForm").addEventListener("submit", async (e) => {

        e.preventDefault();

        showMessage("requestMessage", "Submitting...");

        try {

            const data = await apiRequest("/api/requests", {

                patient_name: $("patientName").value.trim(),

                requester_email: $("emergencyEmail").value.trim(),

                requester_phone: $("emergencyPhone").value.trim(),

                blood_group: $("requestBlood").value,

                city: $("requestCity").value.trim(),

                hospital_name: $("hospitalName").value.trim(),

                units: $("units").value,

                urgency: $("urgency").value

            });

            showMessage("requestMessage", data.message);

            e.target.reset();

        } catch (error) {

            showMessage(
                "requestMessage",
                error.message,
                true
            );

        }

    });


    // =================================
    // CONTACT DONOR REQUEST
    // =================================

    $("contactRequestForm").addEventListener("submit", async (e) => {

        e.preventDefault();

        showMessage(
            "contactMessageStatus",
            "Sending request..."
        );

        try {

            const data = await apiRequest(
                "/api/contact-requests",
                {

                    donor_id: $("contactDonorId").value,

                    requester_name: $("requesterName").value.trim(),

                    requester_email: $("requesterEmail").value.trim(),

                    requester_phone: $("requesterPhone").value.trim(),

                    message: $("contactMessage").value.trim()

                }
            );

            showMessage(
                "contactMessageStatus",
                data.message
            );

            e.target.reset();

            setTimeout(() => {

                $("contactFormContainer").style.display = "none";

            }, 2000);

        } catch (error) {

            showMessage(
                "contactMessageStatus",
                error.message,
                true
            );

        }

    });


    console.log("BloodPixel JavaScript initialized successfully.");

});