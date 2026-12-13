// load employee combo
function loadEmployeeCombo(selected_id = null, callback = null){

    $.ajax({
        url: '/employee-personal-details/load-employee-combo/',
        method: 'GET',
        success: function(response){

            let employee_combo = response.employee_combo;
            let $select = $('#emp_id');

            $select.empty();
            $select.append('<option value="">Select Employee</option>');

            $.each(employee_combo, function(index, e) {
                $select.append(`<option value="${e.id}">${e.id} - ${e.name}</option>`);
            });

            $select.val(selected_id || '');

            if(callback){
                callback();
            }
        },
        error: function() {
            alert("Failed to load employee combo");
        }
    });
}
$(document).ready(function () {
    loadEmployeeCombo();
})
