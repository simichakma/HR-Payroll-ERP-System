let allHotels = [];

// ekhonkar date & time -> 2026-11-29T23:30
function nowDateTime() {
    let now = new Date();
    now.setMinutes(now.getMinutes() - now.getTimezoneOffset());
    return now.toISOString().slice(0, 16);
}

// database er "2026-11-29 23:30:00" -> "2026-11-29T23:30"
function toInputDateTime(value) {
    if (!value) return "";
    return String(value).replace(" ", "T").slice(0, 16);
}


// ==========================================
// LOAD HOTEL GUEST
// ==========================================

function loadHotel() {

    $.ajax({
        url: "/hotel/load-hotel/",
        method: "GET",
        dataType: "json",

        success: function(response) {

            console.log("Hotel Guest Response:", response);

            if (response.status === "success") {

                allHotels = response.hotels || [];

                showHotelList(allHotels);

            } else {

                console.log(response.message);

                $("#guestTableBody").html(`
                    <tr>
                        <td colspan="7" class="text-center text-danger">
                            Failed to load guest data
                        </td>
                    </tr>
                `);
            }
        },

        error: function(xhr) {

            console.log("Hotel Guest Load Error:", xhr.responseText);

            $("#guestTableBody").html(`
                <tr>
                    <td colspan="7" class="text-center text-danger">
                        Failed to load guest data
                    </td>
                </tr>
            `);
        }
    });
}


// ==========================================
// SHOW HOTEL GUEST LIST
// ==========================================

function showHotelList(hotels) {

    let html = "";

    if (hotels.length == 0) {

        html = `
            <tr>
                <td colspan="7" class="text-center text-muted">
                    No Guest Found
                </td>
            </tr>
        `;

        $("#guestTableBody").html(html);

        return;
    }

    $.each(hotels, function(index, guest) {

        // STATUS
        let status = guest.status == "A"
            ? '<span class="badge bg-success">Active</span>'
            : '<span class="badge bg-danger">Inactive</span>';


        // IMAGE
        let image = "No Image";

        if (guest.image) {

            image = `
                <img
                    src="/media/${guest.image}"
                    width="50"
                    height="50"
                    style="object-fit:cover; border-radius:50%;"
                >
            `;
        }


        html += `
            <tr>

                <td>
                    ${index + 1}
                </td>

                <td>
                    ${image}
                </td>

                <td>
                    ${guest.title || ""}
                    ${guest.guest_name || ""}
                </td>

                <td>
                    ${guest.mobile || ""}
                </td>
                <td>
                    ${guest.bed_category || ""}
                </td>
                <td>${status}</td>
                <td>
                    <button
                        type="button"
                        class="btn btn-sm btn-warning editBtn"
                        data-id="${guest.id}"
                    >
                        Edit
                    </button>

                    <button
                        type="button"
                        class="btn btn-sm btn-danger deleteBtn"
                        data-id="${guest.id}"
                    >
                        Delete
                    </button>
                </td>
            </tr>
        `;
    });

    $("#guestTableBody").html(html);
}


// ==========================================
// TITLE DILE GENDER AUTOMATIC
// ==========================================
$(document).on("change", "#title", function () {

    let title = $(this).val();

    if (title == "Mr." || title == "Shri") {
        $("#gender").val("Male");
    }
    else if (title == "Mrs." || title == "Ms." || title == "Shrimati") {
        $("#gender").val("Female");
    }
    else {
        $("#gender").val("");
    }
});


// ==========================================
// SEARCH OLD GUEST
// ==========================================

$(document).on("input", "#oldGuestSearch", function() {

    let search = $(this).val().trim().toLowerCase();

    if (search == "") {

        showHotelList(allHotels);

        return;
    }

    let filteredGuests = allHotels.filter(function(guest) {

        let guestId = String(guest.guest_id || "").toLowerCase();
        let guestName = String(guest.guest_name || "").toLowerCase();
        let mobile = String(guest.mobile || "").toLowerCase();
        let address = String(guest.address || "").toLowerCase();

        return (
            guestId.includes(search) ||
            guestName.includes(search) ||
            mobile.includes(search) ||
            address.includes(search)
        );
    });

    showHotelList(filteredGuests);
});


// ==========================================
// SAVE + UPDATE HOTEL GUEST
// ==========================================

let mode = "save";   // 👈 GLOBAL MODE CONTROL

$(document).on("click", "#saveBtn", function(e) {

    e.preventDefault();

    let id = $("#guest_db_id").val();
    let title = $("#title").val();
    let guest_name = $("#guest_name").val();
    let mobile = $("#mobile").val();
    let gender = $("#gender").val();
    let date_of_birth = $("#date_of_birth").val();
    let nationality = $("#nationality").val();
    let address = $("#address").val();
    let check_in = $("#check_in").val();
    let check_out = $("#check_out").val();
    let booking_source = $("#booking_source").val();
    let guest_category = $("#guest_category").val();
    let bed_category_id = $("#bed_category_id").val();
    let bed_info_id = $("#bed_info_id").val();
    let emergency_guest_contact = $("#emergency_contact").val();
    let entry_by = $("#entry_by").val();
    let status = $("#status").val();

    let transactionmainheads = $("#transactionmainheads").val();
    let transaction_with_method = $("#transaction_with_method").val();
    let transaction_with = $("#transaction_with").val();

    // alert(transactionmainheads);
    // alert(transaction_with_method);
    // alert(transaction_with);
    // return;

    if (!guest_name) {
        alert("Please enter guest name.");
        return;
    }

    if (!mobile) {
        alert("Please enter mobile number.");
        return;
    }

    if (!bed_category_id) {
        alert("Please select bed category.");
        return;
    }

    if (!bed_info_id) {
        alert("Please select bed.");
        return;
    }

    // ======================================
    // SAVE
    // ======================================

    if (mode === "save") {

        $.ajax({
            url: "/hotel/save-hotel/",
            method: "POST",
            headers: {
                "X-CSRFToken": csrftoken
            },

            data: {
                title: title,
                guest_name: guest_name,
                mobile: mobile,
                gender: gender,
                date_of_birth: date_of_birth,
                nationality: nationality,
                address: address,
                check_in: check_in,
                check_out: check_out,
                booking_source: booking_source,
                guest_category: guest_category,
                bed_category_id: bed_category_id,
                bed_info_id: bed_info_id,
                emergency_guest_contact: emergency_guest_contact,
                entry_by: entry_by,
                status: status,
                transactionmainheads: transactionmainheads,
                transaction_with_method: transaction_with_method,
                transaction_with: transaction_with,
            },

            success: function(response) {

                if (response.status === "success") {

                    alert(response.message || "Saved successfully");

                    loadHotel();

                    $("#guest_form")[0].reset();
                    $("#check_in").val(nowDateTime());
                    $("#guest_db_id").val("");

                } else {

                    alert(response.message || "Save failed");
                }
            },

            error: function(xhr) {

                console.log(xhr.responseText);

                alert("Save failed");
            }
        });

    }


    // ======================================
    // UPDATE
    // ======================================

    else if (mode === "update") {

        $.ajax({
            url: "/hotel/update-hotel/",
            method: "POST",
            headers: {
                "X-CSRFToken": csrftoken
            },

            data: {
                id: id,
                title: title,
                guest_name: guest_name,
                mobile: mobile,
                gender: gender,
                date_of_birth: date_of_birth,
                nationality: nationality,
                address: address,
                check_in: check_in,
                check_out: check_out,
                booking_source: booking_source,
                guest_category: guest_category,
                bed_category_id: bed_category_id,
                bed_info_id: bed_info_id,
                emergency_guest_contact: emergency_guest_contact,
                entry_by: entry_by,
                status: status
            },

            success: function(response) {

                if (response.status === "success") {

                    alert(response.message || "Updated successfully");

                    loadHotel();

                    $("#guest_form")[0].reset();
                    $("#check_in").val(nowDateTime());
                    $("#guest_db_id").val("");

                    mode = "save";

                    $("#saveBtn").text("Save Guest");

                } else {

                    alert(response.message || "Update failed");
                }
            },

            error: function(xhr) {

                console.log(xhr.responseText);

                alert("Update failed");
            }
        });
    }

});


// ==========================================
// EDIT HOTEL GUEST
// ==========================================

$(document).on("click", ".editBtn", function(e) {

    e.preventDefault();

    let id = $(this).data("id");

    $("#guest_db_id").val(id);

    $.ajax({
        url: "/hotel/load-hotel/",
        method: "GET",
        dataType: "json",

        success: function(response) {

            let hotels = response.hotels || [];

            $.each(hotels, function(index, guest) {

                if (String(guest.id) === String(id)) {

                    $("#title").val(guest.title || "");
                    $("#guest_name").val(guest.guest_name || "");
                    $("#mobile").val(guest.mobile || "");
                    $("#gender").val(guest.gender || "");
                    $("#date_of_birth").val(guest.date_of_birth || "");
                    $("#nationality").val(guest.nationality || "");
                    $("#address").val(guest.address || "");
                    $("#check_in").val(toInputDateTime(guest.check_in));                  
                    $("#check_out").val(guest.check_out || "");
                    $("#booking_source").val(guest.booking_source || "");
                    $("#guest_category").val(guest.guest_category || "");
                    $("#emergency_contact").val(
                        guest.emergency_guest_contact || ""
                    );
                    $("#entry_by").val(guest.entry_by || "");
                    $("#status").val(guest.status || "A");

                    $("#bed_category_id").val(
                        guest.bed_category || ""
                    );

                    $("#bed_info_id").val(
                        guest.bed_info || ""
                    );

                    mode = "update";

                    $("#saveBtn").text("Update");

                    return false;
                }
            });
        },

        error: function(xhr) {

            console.log(xhr.responseText);

            alert("Failed to load guest information");
        }
    });

});


// ==========================================
// DELETE HOTEL GUEST
// ==========================================

$(document).on("click", ".deleteBtn", function(e) {

    e.preventDefault();

    let id = $(this).data("id");

    if (confirm("Are you sure to delete?")) {

        $.ajax({
            url: "/hotel/delete-hotel/",
            method: "POST",
            headers: {
                "X-CSRFToken": csrftoken
            },

            data: {
                id: id
            },

            success: function(response) {

                if (response.status === "success") {

                    alert(response.message || "Remove successful!");

                    loadHotel();

                    $("#guest_form")[0].reset();
                    $("#check_in").val(nowDateTime());
                    $("#guest_db_id").val("");

                    mode = "save";

                    $("#saveBtn").text("Save Guest");

                } else {

                    alert(response.message || "Error occurred");
                }
            },

            error: function(xhr) {

                console.log(xhr.responseText);

                alert("Delete failed");
            }
        });
    }

});


// ==========================================
// CLEAR HOTEL GUEST FORM
// ==========================================

$(document).on("click", "#clearBtn", function(e) {

    e.preventDefault();

    $("#guest_form")[0].reset();
    $("#check_in").val(nowDateTime());

    $("#guest_db_id").val("");

    mode = "save";

    $("#saveBtn").text("Save Guest");
});


// ==========================================
// PAGE LOAD
// ==========================================

$(document).ready(function() {

    console.log("Hotel Guest JS Loaded");

    $("#check_in").val(nowDateTime());

    loadHotel();

});