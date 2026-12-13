function loadBedInfoCombo(selected_id = null, callback = null) {
    let category_id = $('#bed_category_id').val();
    let $select = $('#bed_info_id');

    $select.empty().append('<option value="">Select Bed Info</option>');

    if (!category_id) {
        if (callback) callback();
        return;
    }

    $.ajax({
        url: '/bed_info/get/',
        method: 'GET',
        data: {
            category_id: category_id
        },
        success: function (response) {
            $.each(response.bed_info || [], function (index, item) {

                let occupancy = String(item.occupancy || '').toLowerCase();
                let status = String(item.status).toUpperCase();

                if ((occupancy == 'vacant' && (status == '1' || status == 'A')) || item.id == selected_id) {
                    $select.append(`<option value="${item.id}">Bed ${item.bed_no} (${item.category_name || ''})</option>`);
                }
            });

            $select.val(selected_id || '');
            if (callback) callback();
        },
        error: function () {
            alert('Failed to load bed info');
        }
    });
}

$(document).on('change', '#bed_category_id', function () {
    loadBedInfoCombo();
});