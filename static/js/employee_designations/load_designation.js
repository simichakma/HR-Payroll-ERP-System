// load designation list
function loadDesignation() {

    $.ajax({
        url: '/load-designation/',
        method: 'GET',
        dataType: 'json',
        success: function (response) {
            let designation_list = response.designation_list;
            let tbody = '';

            $.each(designation_list, function (index, s) {
                tbody += `
                    <tr class="list-row"
                        data-id="${s.id}"
                        data-designation="${s.designation}"
                        data-dept_id="${s.dept_id}"
                        data-status="${s.status}">


                        <td>${index + 1}</td>
                        <td>${s.id}</td>
                        <td>${s.designation}</td>
                        <td>${s.dept_name}</td>
                        <td>${s.status}</td>
                        <td>
                            <button class="btn btn-sm btn-warning editBtn" 
                                data-id="${s.id}"
                                data-designation="${s.designation}"
                                data-dept_id="${s.dept_id}"
                                data-status="${s.status}">

                                Edit
                            </button>                        
                            <button class="btn btn-sm btn-danger deleteBtn" 
                                data-id="${s.id}">
                                Delete
                            </button>
                        </td>
                    </tr>
                `;
            });

            $('#designationTableBody').html(tbody);
        },

        error: function () {
            alert('Failed to load Designation list...');
        }
    });
}

$(document).ready(function () {
    loadDesignation();
})


let mode = "save";   // 👈 GLOBAL

$(document).on('click', '#saveBtn', function (e) {
    e.preventDefault();

    let designation = $('#designation').val();
    let dept_id = $('#dept_id').val();
    let desStatus = $('#desStatus').val();
    let des_id = $('#des_id').val();

    if (!dept_id) {
        alert("Please select Department.");
        return;
    }
    if (!designation) {
        alert("Please enter Designation name.");
        return;
    }

    if (mode === 'save') {
        $.ajax({
            url: '/save-employee-designation/',
            method: 'POST',
            headers: { "X-CSRFToken": csrftoken },
            data: {
                'designation': designation,
                'dept_id': dept_id,
                'status': desStatus
            },
            success: function (response) {
                alert("Saved successfull");
                loadDesignation();
                $('#designation').val('');
            }
        });
    } else if (mode === 'update') {
        $.ajax({
            url: '/update-employee-designation/',
            method: 'POST',
            headers: { "X-CSRFToken": csrftoken },
            data: {
                'designation': designation,
                'dept_id': dept_id,
                'status': desStatus,
                'des_id': des_id,
            },
            success: function (response) {
                alert("Updated successfull");
                loadDesignation();
                $('#designation').val('');
                mode = "save";
                $('#saveBtn').text('Save');
            }
        });
    }
});

// ✅ editBtn handler
$(document).on('click', '.editBtn', function(e) {
    e.preventDefault();

    let dept_id = $(this).data('dept_id');

    $('#designation').val($(this).data('designation'));
    $('#desStatus').val(String($(this).data('status')));
    $('#des_id').val($(this).data('id'));

    loadDepartmentCombo(dept_id, function(){

    });

    mode = 'update';
    $('#saveBtn').text('Update');
});

$(document).on('click', '#cancelBtn', function (e) {
    e.preventDefault();
    $('#addForm')[0].reset();
    $('#des_id').val('');
    $('#dept_id').val('');
    mode = 'save';
    $('#saveBtn').text('Save');
});

//deleteBtn add

$(document).on('click', '.deleteBtn', function(e){
    e.preventDefault();

    let des_id = $(this).data('id');

    if (!confirm("Confirm to remove this designation?")) {
        return;
    }

    $.ajax({
        url: "/remove-designation/",
        method: "POST",
        headers: { "X-CSRFToken": csrftoken },
        data: {
            'des_id': des_id,
        },
        success: function(response) {
            alert("Removed successfully");
            loadDesignation();
        },
        error: function() {
            alert("Failed to remove designation");
        }
    });
})