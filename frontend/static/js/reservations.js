const availabilityForm = document.getElementById("availability-form");
const reservationForm = document.getElementById("reservation-form");
const lookupForm = document.getElementById("lookup-form");

const checkIn = document.getElementById("check-in");
const checkOut = document.getElementById("check-out");
const roomGrid = document.getElementById("room-grid");
const roomSelect = document.getElementById("room-id");
const roomStatus = document.getElementById("room-status");
const reservationStatus = document.getElementById("reservation-status");
const confirmation = document.getElementById("confirmation");
const lookupResult = document.getElementById("lookup-result");
const bookingDates = document.getElementById("booking-dates");
const reserveButton = reservationForm.querySelector("button");

let selectedDates = null;
let requestVersion = 0;
let submitting = false;

const today = new Date(Date.now() - 5 * 60 * 60 * 1000)
    .toISOString()
    .slice(0, 10);

checkIn.min = today;
checkOut.min = today;

reserveButton.disabled = true;


function formatPrice(value) {
    return new Intl.NumberFormat("es-PE", {
        style: "currency",
        currency: "PEN",
    }).format(Number(value));
}


function showStatus(element, message, type = "") {
    element.textContent = message;
    element.className = type;
}


function addText(parent, tag, text) {
    const element = document.createElement(tag);
    element.textContent = text;
    parent.appendChild(element);
}


async function apiRequest(url, options = {}) {
    const response = await fetch(url, options);
    const data = await response.json().catch(() => null);

    if (!response.ok) {
        throw new Error(
            data?.error || `Error de solicitud (${response.status}).`
        );
    }

    return data;
}


function clearSelection() {
    selectedDates = null;

    roomSelect.replaceChildren(
        new Option("Seleccionar habitación", "")
    );

    bookingDates.textContent = "Selecciona las fechas de tu estancia.";
    reserveButton.disabled = true;
}


async function loadRooms(dates = null) {
    const version = ++requestVersion;

    clearSelection();
    roomGrid.replaceChildren();

    showStatus(roomStatus, "Consultando habitaciones...");

    try {
        const query = dates
            ? `?${new URLSearchParams(dates)}`
            : "";

        const rooms = await apiRequest(`/api/rooms${query}`);

        if (version !== requestVersion) return;

        selectedDates = dates;

        rooms.forEach(room => {
            const card = document.createElement("article");
            card.className = "room-card";

            addText(card, "h3", `Habitación ${room.room_number}`);
            addText(card, "p", `Tipo: ${room.room_type}`);
            addText(card, "p", `Capacidad: ${room.capacity} huéspedes`);
            addText(card, "strong",
                `${formatPrice(room.price_per_night)} por noche`);

            roomGrid.appendChild(card);

            if (dates) {
                roomSelect.add(
                    new Option(
                        `Habitación ${room.room_number} - ${room.room_type}`,
                        room.id
                    )
                );
            }
        });

        if (dates) {
            bookingDates.textContent =
                `Estancia: ${dates.check_in} al ${dates.check_out}`;
        }

        reserveButton.disabled =
            submitting || !dates || rooms.length === 0;

        showStatus(
            roomStatus,
            rooms.length
                ? `${rooms.length} habitaciones encontradas.`
                : "No se encontraron habitaciones disponibles."
        );

    } catch (error) {
        if (version === requestVersion) {
            showStatus(roomStatus, error.message, "error");
        }
    }
}


function invalidateDates() {
    requestVersion++;
    clearSelection();
    roomGrid.replaceChildren();

    showStatus(roomStatus, "Busca disponibilidad para las nuevas fechas.");
}

checkIn.addEventListener("change", invalidateDates);
checkOut.addEventListener("change", invalidateDates);


availabilityForm.addEventListener("submit", event => {
    event.preventDefault();

    if (checkIn.value < today || checkOut.value <= checkIn.value) {
        showStatus(roomStatus, "Selecciona un rango de fechas válido.", "error");
        return;
    }

    loadRooms({
        check_in: checkIn.value,
        check_out: checkOut.value,
    });
});


reservationForm.addEventListener("submit", async event => {
    event.preventDefault();

    if (!selectedDates || submitting) return;

    const dates = selectedDates;

    submitting = true;
    reserveButton.disabled = true;
    confirmation.hidden = true;

    showStatus(reservationStatus, "Procesando reserva...");

    const payload = {
        room_id: Number(roomSelect.value),
        guest_name: document.getElementById("guest-name").value.trim(),
        guest_email: document.getElementById("guest-email").value.trim(),
        guest_count: Number(document.getElementById("guest-count").value),
        ...dates,
    };

    try {
        const reservation = await apiRequest("/api/reservations", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify(payload),
        });

        document.getElementById("confirmation-code").textContent =
            reservation.confirmation_code;

        document.getElementById("total-price").textContent =
            formatPrice(reservation.total_price);

        confirmation.hidden = false;

        showStatus(reservationStatus, "Reserva registrada correctamente.", "success");

        reservationForm.reset();

        if (selectedDates === dates) {
            await loadRooms(dates);
        }

    } catch (error) {
        showStatus(reservationStatus, error.message, "error");

    } finally {
        submitting = false;

        reserveButton.disabled =
            !selectedDates || roomSelect.options.length <= 1;
    }
});


lookupForm.addEventListener("submit", async event => {
    event.preventDefault();

    const code = document.getElementById("lookup-code").value.trim();

    showStatus(lookupResult, "Consultando reserva...");

    try {
        const reservation = await apiRequest(
            `/api/reservations/${encodeURIComponent(code)}`
        );

        lookupResult.replaceChildren();

        addText(lookupResult, "h3", "Reserva encontrada");
        addText(lookupResult, "p", `Habitación: ${reservation.room_number}`);
        addText(lookupResult, "p", `Tipo: ${reservation.room_type}`);
        addText(lookupResult, "p", `Llegada: ${reservation.check_in}`);
        addText(lookupResult, "p", `Salida: ${reservation.check_out}`);
        addText(lookupResult, "p", `Huéspedes: ${reservation.guest_count}`);
        addText(lookupResult, "p",
            `Total: ${formatPrice(reservation.total_price)}`);

    } catch (error) {
        showStatus(lookupResult, error.message, "error");
    }
});


loadRooms();