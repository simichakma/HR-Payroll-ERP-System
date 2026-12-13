// load organization list
function loadOrganization() {

    $.ajax({
        url: '/load-organization/',
        method: 'GET',
        dataType: 'json',
        success: function (response) {
            let organization_list = response.organization_list;
            let tbody = '';

            $.each(organization_list, function (index, s) {
                tbody += `
                    <tr class="list-row">

                        <td>${index + 1}</td>
                        <td>${s.emp_id} - ${s.emp_name || ''}</td>
                        <td>${s.joining_date}</td>
                        <td>${s.location_name || s.joining_location || ''}</td>
                        <td>${s.dept_name || ''}</td>
                        <td>${s.designation_name || ''}</td>                        
                        <td>${s.status == 1 ? 'Active' : 'Inactive'}</td>
                        <td class="text-nowrap">
                            <button class="btn btn-sm btn-warning editBtn" 
                                data-id="${s.id}"
                                data-emp_id="${s.emp_id}"
                                data-joining_date="${s.joining_date}"
                                data-joining_location="${s.joining_location}"
                                data-department="${s.department}"
                                data-designation="${s.designation}"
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

            if (organization_list.length === 0) {
                tbody = `<tr><td colspan="8" class="text-center">No Data Found</td></tr>`;
            }

            $('#organizationTableBody').html(tbody);
        },

        error: function () {
            alert('Failed to load Organization list...');
        }
    });
}

$(document).ready(function () {
    loadOrganization();
})


// // save organization

let mode = "save";   // 👈 GLOBAL

$(document).on('click', '#saveBtn', function (e) {
    e.preventDefault();

    let emp_id = $('#emp_id').val();
    let joining_date = $('#joining_date').val();
    let joining_location = $('#joining_location').val();
    let department = $('#dept_id').val();
    let designation = $('#designation').val();
    let orgStatus = $('#orgStatus').val();
    let org_id = $('#org_id').val();

    if (!emp_id) {
        alert("Please select Employee.");
        return;
    }
    if (!joining_date) {
        alert("Please select Joining Date.");
        return;
    }
    if (!joining_location) {
        alert("Please enter Joining Location ID.");
        return;
    }
    if (!department) {
        alert("Please select Department.");
        return;
    }
    if (!designation) {
        alert("Please select Designation.");
        return;
    }

    if (mode === 'save') {
        $.ajax({
            url: '/save-employee-organization/',
            method: 'POST',
            headers: { "X-CSRFToken": csrftoken },
            data: {
                'emp_id': emp_id,
                'joining_date': joining_date,
                'joining_location': joining_location,
                'department': department,
                'designation': designation,
                'status': orgStatus
            },
            success: function (response) {
                alert("Saved successfull");
                loadOrganization();
                clearOrganizationForm();
            },
            error: function () {
                alert("Failed to save");
            }
        });
    } else if (mode === 'update') {
        $.ajax({
            url: '/update-employee-organization/',
            method: 'POST',
            headers: { "X-CSRFToken": csrftoken },
            data: {
                'emp_id': emp_id,
                'joining_date': joining_date,
                'joining_location': joining_location,
                'department': department,
                'designation': designation,
                'status': orgStatus,
                'org_id': org_id,
            },
            success: function (response) {
                alert("Updated successfull");
                loadOrganization();
                clearOrganizationForm();
            },
            error: function () {
                alert("Failed to update");
            }
        });
    }
});

// ✅ editBtn handler
$(document).on('click', '.editBtn', function(e) {
    e.preventDefault();

    let department = $(this).data('department');
    let designation = $(this).data('designation');

    $('#org_id').val($(this).data('id'));
    $('#emp_id').val(String($(this).data('emp_id')));
    $('#joining_date').val($(this).data('joining_date'));
    $('#joining_location').val($(this).data('joining_location'));
    $('#orgStatus').val(String($(this).data('status')));

    loadDepartmentCombo(department, function(){
        loadDesignationCombo(designation, function(){

        });
    });

    mode = 'update';
    $('#saveBtn').text('Update');
});

// clear form
function clearOrganizationForm() {
    $('#addForm')[0].reset();
    $('#org_id').val('');
    $('#dept_id').val('');
    $('#designation').html('<option value="">Select Designation</option>');
    mode = 'save';
    $('#saveBtn').text('Save');
}

$(document).on('click', '#cancelBtn', function (e) {
    e.preventDefault();
    clearOrganizationForm();
});

//deleteBtn add

$(document).on('click', '.deleteBtn', function(e){
    e.preventDefault();

    let org_id = $(this).data('id');

    if (!confirm("Confirm to remove this organization detail?")) {
        return;
    }

    $.ajax({
        url: "/remove-organization/",
        method: "POST",
        headers: { "X-CSRFToken": csrftoken },
        data: {
            'org_id': org_id,
        },
        success: function(response) {
            alert("Removed successfully");
            loadOrganization();
        },
        error: function() {
            alert("Failed to remove");
        }
    });
})