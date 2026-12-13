function loadDepartmentCombo(selected_id = null, callback = null){

    $.ajax({
        url: '/load-department-combo/',
        method: 'GET',
        success: function(response){

            let department_combo = response.department_combo;
            let $select = $('#dept_id');

            $select.empty(); // Clear existing options
            $select.append('<option value="">Select Department</option>');

            $.each(department_combo, function(index, e) {
                $select.append(`<option value="${e.id}">${e.name}</option>`);
            });

            $select.val(selected_id || '');

            if(callback){
                callback();
            }
        },
        error: function() {
            alert("Failed to load department combo");
        }
    });
}

$(document).ready(function () {

    loadDepartmentCombo();

});