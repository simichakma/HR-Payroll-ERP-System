// =========================================================
// BED LIST LOAD 
// =========================================================
function loadBedList() {

    let filter = $('input[name="bedFilter"]:checked').val();

    $.ajax({
        url: '/bed-transfer/bed-status/',
        method: 'GET',
        dataType: 'json',
        data: {
            'filter': filter
        },
        success: function (response) {

            // Total / Vacant / Occupied
            $('#sumTotal').text(response.summary.total);
            $('#sumVacant').text(response.summary.vacant);
            $('#sumOccupied').text(response.summary.occupied);

            let bed_list = response.bed_status;
            let tbody = '';

            $.each(bed_list, function (index, s) {

                let badge = '<span class="badge bg-danger">Occupied</span>';
                let action = '-';

                if (s.occupancy === 'vacant') {
                    badge = '<span class="badge bg-success">Vacant</span>';
                    action = `
                        <button class="btn btn-sm btn-primary selectBedBtn"
                            data-id="${s.id}"
                            data-category-id="${s.category_id}"
                            data-category-name="${s.category_name}"
                            data-bed-no="${s.bed_no}">
                            Select
                        </button>
                    `;
                }

                tbody += `
                    <tr>
                        <td>${index + 1}</td>
                        <td>${s.category_name} <div class="small text-muted">${s.guest_name}</div></td>
                        <td>${s.bed_no}</td>
                        <td>${badge}</td>
                        <td class="text-center">${action}</td>
                    </tr>
                `;
            });

            if (tbody === '') {
                tbody = '<tr><td colspan="5" class="text-center">No Bed Found</td></tr>';
            }

            $('#bedStatusBody').html(tbody);
        },

        error: function () {
            alert('Failed to load Bed list...');
        }
    });
}

// =========================================================
// TRANSFER LIST LOAD
// =========================================================
function loadBedTransfer(user_id = '') {

    if (!user_id) {
        $('#bedTransferBody').html('<tr><td colspan="9" class="text-center text-muted">Select a guest to view their transfer list</td></tr>');
        return;
    }

    $.ajax({
        url: '/bed-transfer/load/',
        method: 'GET',
        dataType: 'json',
        data: {
            'user_id': user_id
        },
        success: function (response) {

            let transfer_list = response.bed_transfer_list;
            let tbody = '';

            $.each(transfer_list, function (index, s) {
                tbody += `
                    <tr class="list-row">
                        <td>${index + 1}</td>
                        <td>${s.user_id}</td>
                        <td>${s.guest_name}</td>
                        <td>${s.from_category} - Bed ${s.from_bed_no}</td>
                        <td>${s.to_category} - Bed ${s.to_bed_no}</td>
                        <td>${s.transfer_date.replace('T', ' ')}</td>
                        <td>${s.transfer_by}</td>
                        <td>${s.status == 1 ? 'Active' : 'Inactive'}</td>
                        <td>
                            <button class="btn btn-sm btn-warning editBtn"
                                data-id="${s.id}"
                                data-user-id="${s.user_id}"
                                data-guest-name="${s.guest_name}"
                                data-from="${s.from_category} - Bed ${s.from_bed_no}"
                                data-to="${s.to_category} - Bed ${s.to_bed_no}"
                                data-date="${s.transfer_date}"
                                data-status="${s.status}">
                                Select
                            </button>
                            <button class="btn btn-sm btn-danger deleteBtn"
                                data-id="${s.id}">
                                Delete
                            </button>
                        </td>
                    </tr>
                `;
            });

            if (tbody === '') {
                tbody = '<tr><td colspan="9" class="text-center">No transfer found for this guest</td></tr>';
            }

            $('#bedTransferBody').html(tbody);
        },

        error: function () {
            alert('Failed to load transfer list...');
        }
    });
}


// =========================================================
// DATE TIME
// =========================================================
function todayDateTime() {
    let d = new Date();
    d.setMinutes(d.getMinutes() - d.getTimezoneOffset());
    return d.toISOString().slice(0, 16);
}


$(document).ready(function () {
    loadBedList();
    loadBedTransfer();
    $('#transfer_date').val(todayDateTime());
})



let mode = "save";   // GLOBAL


// =========================================================
// FILTER (All / Vacant / Occupied)
// =========================================================
$(document).on('change', 'input[name="bedFilter"]', function () {
    loadBedList();
});


// =========================================================
// BED LIST -> SELECT (To Category / To Bed)
// =========================================================
$(document).on('click', '.selectBedBtn', function (e) {
    e.preventDefault();

    if (mode === 'update') {
        return;
    }

    $('#to_category_id').val($(this).data('category-id'));
    $('#to_bed').val($(this).data('id'));
    $('#to_category_name').val($(this).data('category-name'));
    $('#to_bed_no').val($(this).data('bed-no'));

    $('#bedStatusBody tr').removeClass('table-info');
    $(this).closest('tr').addClass('table-info');
});


// =========================================================
// SAVE / UPDATE
// =========================================================
$(document).on('click', '#saveBtn', function (e) {
    e.preventDefault();

    let transfer_id = $('#transfer_id').val();
    let booking_id = $('#booking_id').val();
    let to_bed = $('#to_bed').val();

    if (mode === 'save') {

        if (!booking_id) {
            alert("Please select Guest.");
            return;
        }

        if (!to_bed) {
            alert("Please select a Vacant bed from Bed List.");
            return;
        }

        if (!confirm("Are you sure to transfer this bed?")) {
            return;
        }

        $.ajax({
            url: '/bed-transfer/save/',
            method: 'POST',
            headers: { "X-CSRFToken": csrftoken },
            data: {
                'booking_id': booking_id,
                'user_id': $('#user_id').val(),
                'from_category_id': $('#from_category_id').val(),
                'from_bed': $('#from_bed').val(),
                'to_category_id': $('#to_category_id').val(),
                'to_bed': to_bed,
                'transfer_date': $('#transfer_date').val(),
                'status': $('#status').val()
            },
            success: function (response) {
                alert(response.message);

                let guestId = $('#user_id').val();
                loadBedList();
                loadBedTransfer();
                clearForm();
                loadBedTransfer(guestId);
            }
        });

    } else if (mode === 'update') {

        $.ajax({
            url: '/bed-transfer/update/',
            method: 'POST',
            headers: { "X-CSRFToken": csrftoken },
            data: {
                'transfer_id': transfer_id,
                'transfer_date': $('#transfer_date').val(),
                'status': $('#status').val()
            },
            success: function (response) {
                alert(response.message);
                loadBedTransfer();
                clearForm();
            }
        });
    }
});


// =========================================================
// SELECT (edit)
// =========================================================
$(document).on('click', '.editBtn', function (e) {
    e.preventDefault();

    $('#transfer_id').val($(this).data('id'));

    $('#bedGuestSearch').val($(this).data('user-id') + ' - ' + $(this).data('guest-name')).prop('disabled', true);
    $('#guest_id_show').val($(this).data('user-id'));
    $('#guest_name_show').val($(this).data('guest-name'));

    $('#from_category_name').val($(this).data('from'));
    $('#to_category_name').val($(this).data('to'));

    $('#transfer_date').val($(this).data('date'));
    $('#status').val(String($(this).data('status')));

    mode = 'update';
    $('#saveBtn').text('Update');
});


// =========================================================
// CLEAR
// =========================================================
$(document).on('click', '#clearBtn', function (e) {
    e.preventDefault();
    clearForm();
});

function clearForm() {
    $('#bedTransferForm')[0].reset();
    $('#transfer_id, #booking_id, #user_id').val('');
    $('#from_category_id, #from_bed, #to_category_id, #to_bed').val('');
    $('#bedTransferForm input[readonly]').val('');
    $('#bedGuestSearch').prop('disabled', false);
    $('#transfer_date').val(todayDateTime());
    $('#bedStatusBody tr').removeClass('table-info');

    mode = 'save';
    $('#saveBtn').text('Transfer');


    loadBedTransfer();      
}


// =========================================================
// DELETE
// =========================================================
$(document).on('click', '.deleteBtn', function (e) {
    e.preventDefault();

    let transfer_id = $(this).data('id');

    if (!confirm("Confirm to remove this transfer?")) {
        return;
    }

    $.ajax({
        url: '/bed-transfer/remove/',
        method: 'POST',
        headers: { "X-CSRFToken": csrftoken },
        data: {
            'transfer_id': transfer_id
        },
        success: function (response) {
            alert(response.message);
            loadBedTransfer();
        },
        error: function () {
            alert("Failed to remove transfer");
        }
    });
});