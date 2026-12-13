// load designation combo 
function loadDesignationCombo(selected_id = null, callback = null){

    let dept_id = $('#dept_id').val();
    let $select = $('#designation');

    $select.empty();
    $select.append('<option value="">Select Designation</option>');

    if (!dept_id) {
        if(callback){
            callback();
        }
        return;
    }

    $.ajax({
        url: '/load-designation-combo/',
        method: 'GET',
        data: {
            dept_id: dept_id
        },
        success: function(response){

            let designation_combo = response.designation_combo;

            $.each(designation_combo, function(index, e) {
                $select.append(`<option value="${e.id}">${e.name}</option>`);
            });

            $select.val(selected_id || '');

            if(callback){
                callback();
            }
        },
        error: function() {
            alert("Failed to load designation combo");
        }
    });
}

$(document).on('change', '#dept_id', function () {
    loadDesignationCombo();
});