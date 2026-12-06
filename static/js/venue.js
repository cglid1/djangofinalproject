function venueSection(label, text) {
    return text ? `<h6 class="mt-3">${label}</h6><p class="mb-0">${text}</p>` : "";
}

function renderVenueDetails(venue) {
    const { lat, long } = venue.location ?? {};
    const maplink = lat && long
        ? `<a href="https://www.google.com/maps?q=${lat},${long}" target="_blank" rel="noopener">View on map</a>`
        : "";

    $("#venue-modal-title").text(venue.name);
    $("#venue-modal-body").html(`
        <p class="mb-0">${venue.address?.line1 ?? ""}</p>
        <p>${venue.city?.name ?? ""}, ${venue.state?.name ?? ""} ${venue.postalCode ?? ""} ${maplink}</p>
        ${venueSection("Upcoming events", venue.upcomingEvents?._total)}
        ${venueSection("Parking", venue.parkingDetail)}
        ${venueSection("Accessible seating", venue.accessibleSeatingDetail)}
        ${venueSection("Box office hours", venue.boxOfficeInfo?.openHoursDetail)}
        ${venueSection("General rules", venue.generalInfo?.generalRule)}
    `);
}

function loadVenueDetails(venueId) {
    $("#venue-modal-title").text("Venue info");
    $("#venue-modal-body").html('<div class="text-center py-4"><div class="spinner-border" role="status"></div></div>');
    bootstrap.Modal.getOrCreateInstance("#venue-modal").show();

    $.ajax({
        type: "GET",
        url: `/venue/${venueId}/`,
        dataType: "json",
        success: renderVenueDetails,
        error: () => $("#venue-modal-body").html('<div class="alert alert-danger mb-0">Could not load venue details.</div>')
    });
}

$(document).ready(function () {
    $(document).on("click", ".venue-info-btn", function () {
        loadVenueDetails($(this).data("venue-id"));
    });
});
