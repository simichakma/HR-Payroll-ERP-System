// load employee list
function loadEmployee() {

    $.ajax({
        url: '/employee-personal-details/load/',
        method: 'GET',
        dataType: 'json',
        success: function (response) {
            let employee_list = response.employee_list;
            let tbody = '';

            $.each(employee_list, function (index, s) {
                tbody += `
                    <tr class="list-row">

                        <td>${index + 1}</td>
                        <td>
                            ${s.image_url
                                ? `<img src="${s.image_url}" alt="Photo" style="width:40px; height:40px; object-fit:cover; border-radius:50%;">`
                                : '-'}
                        </td>
                        <td>${s.employee_id || ''}</td>
                        <td>${s.name || ''}</td>
                        <td>${s.gender || ''}</td>
                        <td>${s.phn_no || ''}</td>
                        <td>${s.email || ''}</td>
                        <td>${s.blood_group || ''}</td>
                        <td>${s.location_id || ''}</td>
                        <td>${s.status == 1 ? 'Active' : 'Inactive'}</td>
                        <td class="text-nowrap">
                            <button class="btn btn-sm btn-warning editBtn" 
                                data-employee_id="${s.employee_id || ''}"
                                data-name="${s.name || ''}"
                                data-fathers_name="${s.fathers_name || ''}"
                                data-mothers_name="${s.mothers_name || ''}"
                                data-dob="${s.dob || ''}"
                                data-gender="${s.gender || ''}"
                                data-religion="${s.religion || ''}"
                                data-marital_status="${s.marital_status || ''}"
                                data-nationality="${s.nationality || ''}"
                                data-nid_no="${s.nid_no || ''}"
                                data-phn_no="${s.phn_no || ''}"
                                data-blood_group="${s.blood_group || ''}"
                                data-email="${s.email || ''}"
                                data-location_id="${s.location_id || ''}"
                                data-address="${s.address || ''}"
                                data-status="${s.status}">
                                Edit
                            </button>                        
                            <button class="btn btn-sm btn-danger deleteBtn" 
                                data-employee_id="${s.employee_id || ''}">
                                Delete
                            </button>
                        </td>
                    </tr>
                `;
            });

            if (employee_list.length === 0) {
                tbody = `<tr><td colspan="11" class="text-center">No Employee Found</td></tr>`;
            }

            $('#employeeTableBody').html(tbody);
        },

        error: function () {
            alert('Failed to load Employee list...');
        }
    });
}

$(document).ready(function () {
    loadEmployee();
})


// // save employee

let mode = "save";   // 👈 GLOBAL

$(document).on('click', '#saveBtn', function (e) {
    e.preventDefault();

    let name = $('#name').val();
    let phn_no = $('#phn_no').val();
    let email = $('#email').val();
    let employee_id = $('#employee_id').val();

    if (!name) {
        alert("Please enter employee name.");
        return;
    }
    if (!phn_no) {
        alert("Please enter phone number.");
        return;
    }
    if (!email) {
        alert("Please enter email.");
        return;
    }

    // photo shoho pathanor jonno FormData
    let formData = new FormData(document.getElementById('employeeForm'));
    formData.set('tran_user_type', '3');

    if (mode === 'save') {
        $.ajax({
            url: '/employee-personal-details/save/',
            method: 'POST',
            headers: { "X-CSRFToken": csrftoken },
            data: formData,
            processData: false,
            contentType: false,
            success: function (response) {
                alert(response.message || "Saved successfull");
                loadEmployee();
                clearEmployeeForm();
            },
            error: function (xhr) {
                alert((xhr.responseJSON && xhr.responseJSON.message) || "Save failed");
            }
        });
    } else if (mode === 'update') {

        formData.set('employee_id', employee_id);

        $.ajax({
            url: '/employee-personal-details/update/',
            method: 'POST',
            headers: { "X-CSRFToken": csrftoken },
            data: formData,
            processData: false,
            contentType: false,
            success: function (response) {
                alert(response.message || "Updated successfull");
                loadEmployee();
                clearEmployeeForm();
            },
            error: function (xhr) {
                alert((xhr.responseJSON && xhr.responseJSON.message) || "Update failed");
            }
        });
    }
});

// ✅ editBtn handler
$(document).on('click', '.editBtn', function(e) {
    e.preventDefault();

    $('#employee_id').val($(this).data('employee_id'));
    $('#name').val($(this).data('name'));
    $('#fathers_name').val($(this).data('fathers_name'));
    $('#mothers_name').val($(this).data('mothers_name'));
    $('#dob').val($(this).data('dob'));
    $('#gender').val($(this).data('gender'));
    $('#religion').val($(this).data('religion'));
    $('#marital_status').val($(this).data('marital_status'));
    $('#nationality').val($(this).data('nationality'));
    $('#nid_no').val($(this).data('nid_no'));
    $('#phn_no').val($(this).data('phn_no'));
    $('#blood_group').val($(this).data('blood_group'));
    $('#email').val($(this).data('email'));
    $('#location_id').val($(this).data('location_id'));
    $('#address').val($(this).data('address'));
    $('#status').val(String($(this).data('status')));
    $('#image').val('');

    mode = 'update';
    $('#saveBtn').text('Update');

    $('html, body').animate({ scrollTop: 0 }, 300);
});

// clear form
function clearEmployeeForm() {
    $('#employeeForm')[0].reset();
    $('#employee_id').val('');
    $('#tran_user_type').val('3');
    $('#status').val('1');
    $('#image').val('');
    mode = 'save';
    $('#saveBtn').text('Save');
}

$(document).on('click', '#cancelBtn', function (e) {
    e.preventDefault();
    clearEmployeeForm();
});

//deleteBtn add

$(document).on('click', '.deleteBtn', function(e){
    e.preventDefault();

    let employee_id = $(this).data('employee_id');

    if (!confirm("Confirm to delete this employee?")) {
        return;
    }

    $.ajax({
        url: "/employee-personal-details/remove/",
        method: "POST",
        headers: { "X-CSRFToken": csrftoken },
        data: {
            'employee_id': employee_id,
        },
        success: function(response) {
            alert(response.message || "Removed successfully");
            loadEmployee();
        },
        error: function() {
            alert("Failed to remove employee");
        }
    });
})