// load division combo
function loadDivisionCombo(selected_id = null, callback = null){

    $.ajax({
        url: '/get-divisions-combo/',
        method: 'GET',
        success: function(response){

            let divisions_combo = response.divisions_combo;
            let $select = $('#joining_location');

            $select.empty();
            $select.append('<option value="">Select Division</option>');

            $.each(divisions_combo, function(index, e) {
                $select.append(`<option value="${e.id}">${e.division}</option>`);
            });

            $select.val(selected_id || '');

            if(callback){
                callback();
            }
        },
        error: function() {
            alert("Failed to load division combo");
        }
    });
}
$(document).ready(function () {
    loadDivisionCombo();
})