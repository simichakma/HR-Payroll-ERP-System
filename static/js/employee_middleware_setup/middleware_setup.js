// ==========================================
// LOAD MIDDLEWARE LIST
// ==========================================
function loadMiddleware(callback) {   

    let emp_id = $('#emp_id').val() || '';
    let salary_month = $('#salaryMonth').val() || '';
    let salary_year = $('#salaryYear').val() || '';

    $.ajax({
        url: '/salary-middleware/get/',
        method: 'GET',
        data: {
            emp_id: emp_id,
            salary_month: salary_month,
            salary_year: salary_year
        },
        dataType: 'json',

        success: function(response) {

            let middleware_list = response.middleware_list || [];
            let tbody = '';

            $.each(middleware_list, function(index, a) {

                tbody += `
                    <tr class="middleware-row"
                        data-emp_id="${a.emp_id || ''}"
                        data-head_id="${a.head_id || ''}">

                        <td>${index + 1}</td>
                        <td>${a.emp_id || ''} - ${a.employee_name || ''}</td>
                        <td>${a.head_id || ''} - ${a.head_name || ''}</td>
                        <td>${a.salary_month || ''} / ${a.salary_year || ''}</td>
                        <td class="text-end">${Number(a.amount || 0).toFixed(2)}</td>
                        <td>${a.status == 1 ? 'Active' : 'Inactive'}</td>

                        <td>
                            <button type="button"
                                class="btn btn-sm btn-warning editBtn"
                                data-id="${a.id || ''}"
                                data-emp_id="${a.emp_id || ''}"
                                data-emp_name="${a.employee_name || ''}"
                                data-head_id="${a.head_id || ''}"
                                data-head_name="${a.head_name || ''}"
                                data-amount="${a.amount || ''}"
                                data-month="${a.salary_month || ''}"
                                data-year="${a.salary_year || ''}"
                                data-status="${a.status}">
                                Edit
                            </button>

                            <button type="button"
                                class="btn btn-sm btn-danger deleteBtn"
                                data-id="${a.id || ''}">
                                Delete
                            </button>
                        </td>
                    </tr>
                `;
            });

            if (middleware_list.length === 0) {
                tbody = `
                    <tr>
                        <td colspan="7" class="text-center">No Middleware Found</td>
                    </tr>
                `;
            }

            $('#middlewareRows').html(tbody);

            console.log("Records loaded:", middleware_list.length);

            if (typeof callback === 'function') {
                callback(middleware_list.length);
            }
        },

        error: function(xhr) {
            console.error("AJAX Error:", xhr.status, xhr.responseText);
            alert('Failed to load middleware list.');
        }
    });
}


$(document).ready(function() {

    setTimeout(loadMiddleware, 500);

});

$(document).on('click', '.employee-search-row', function() {
    setTimeout(loadMiddleware, 0);
});

$(document).on('keydown', '#employeeSearch', function(e) {
    if (e.key === 'Enter') {
        setTimeout(loadMiddleware, 0);
    }
});

$(document).on('change', '#emp_id', function() {
    loadMiddleware();
});


// ==========================================
// EMPLOYEE SEARCH BOX KHALI -> SHOB EMPLOYEE
// ==========================================
$(document).on('input', '#employeeSearch', function() {

    if ($(this).val().trim() === '') {
        $('#emp_id').val('');
        loadMiddleware();
    }
});


// ==========================================
// IMPORT FORM SETUP
// ==========================================
$(document).on('click', '#importBtn', function(e) {
    e.preventDefault();

    let salary_month = $('#salaryMonth').val();
    let salary_year = $('#salaryYear').val();

    if (!salary_month || !salary_year) {
        alert("Please select salary month and year.");
        return;
    }

    $.ajax({
        url: '/salary-middleware/import-from-setup/',
        method: 'POST',
        headers: { "X-CSRFToken": csrftoken },
        data: {
            'salary_month': salary_month,
            'salary_year': salary_year,
        },
        success: function(response){

            clearMiddlewareForm(true);

            loadMiddleware(function(total) {
                alert("Are you sure to import");
                alert("✅ Import Completed! ");
            });
        },
        error: function(xhr){
            alert((xhr.responseJSON && xhr.responseJSON.message) || "Import failed");
        }
    });
});

// ==========================================
// SEARCH LIST 
// ==========================================
$(document).on('input', '#middlewareSearch', function() {

    let search = $(this).val().trim().toLowerCase();

    $('#middlewareRows .middleware-row').each(function() {
        $(this).toggle($(this).text().toLowerCase().includes(search));
    });
});


// ==========================================
// SAVE (PROCESS SALARY) / UPDATE
// ==========================================
let mode = "save";   // 👈 GLOBAL

$(document).on('click', '#saveBtn', function(e){
    e.preventDefault();

    let middleware_id = $('#middlewareId').val();
    let emp_id = $('#emp_id').val();
    let head_id = $('#head_id').val();
    let amount = $('#amount').val();
    let salary_month = $('#salaryMonth').val();
    let salary_year = $('#salaryYear').val();
    let status = $('#status').val();

    if (!salary_month || !salary_year) {
        alert("Please select salary month and year.");
        return;
    }
    if (!emp_id) {
        alert("Please select employee.");
        return;
    }
    if (!head_id) {
        alert("Please select transaction head.");
        return;
    }
    if (amount === '' || Number(amount) < 0) {
        alert("Please enter valid amount.");
        return;
    }

    // // DUPLICATE CHECK 
    // if (mode === 'save') {

    //     let duplicate = false;

    //     $('#middlewareRows .middleware-row').each(function () {
    //         if ($(this).data('emp_id') == emp_id && $(this).data('head_id') == head_id) {
    //             duplicate = true;
    //             return false;
    //         }
    //     });

    //     if (duplicate) {
    //         alert("❌ This employee already has this head for this month!");
    //         $('#headSearch').focus();
    //         return;
    //     }
    // }

    if(mode === 'save') {

        // CONFIRM ALERT
        let month_name = $('#salaryMonth option:selected').text();

        if (!confirm("Are you sure to process salary for " + month_name + " " + salary_year + "?")) {
            return;
        }

        $.ajax({
            url: '/salary-middleware/save/',
            method: 'POST',
            headers: { "X-CSRFToken": csrftoken },
            data: {
                'emp_id': emp_id,
                'head_id': head_id,
                'amount': amount,
                'salary_month': salary_month,
                'salary_year': salary_year,
                'status': status,
            },
            success: function(response){
                alert(response.message || "Saved successfull");
                clearMiddlewareForm(false);
                loadMiddleware();
            },
            error: function(xhr){
                alert((xhr.responseJSON && xhr.responseJSON.message) || "Save failed");
            }
        });
    } else if(mode === 'update') {
        $.ajax({
            url: '/salary-middleware/update/',
            method: 'POST',
            headers: { "X-CSRFToken": csrftoken },
            data: {
                'id': middleware_id,
                'emp_id': emp_id,
                'head_id': head_id,
                'amount': amount,
                'salary_month': salary_month,
                'salary_year': salary_year,
                'status': status,
            },
            success: function(response){
                alert(response.message || "Updated successfull");
                clearMiddlewareForm(false);
                loadMiddleware();
            },
            error: function(xhr){
                alert((xhr.responseJSON && xhr.responseJSON.message) || "Update failed");
            }
        });
    }

});


// ==========================================
// EDIT
// ==========================================
$(document).on('click', '.editBtn', function(e) {
    e.preventDefault();

    $("#middlewareId").val($(this).data('id'));

    $("#emp_id").val($(this).data('emp_id'));
    $("#employeeSearch").val($(this).data('emp_id') + ' - ' + $(this).data('emp_name'));

    $("#head_id").val($(this).data('head_id'));
    $("#headSearch").val($(this).data('head_id') + ' - ' + $(this).data('head_name'));

    $("#amount").val($(this).data('amount'));
    $("#salaryMonth").val(String($(this).data('month')));
    $("#salaryYear").val(String($(this).data('year')));
    $("#status").val(String($(this).data('status')));

    mode = "update";
    $('#saveBtn').text('Update');
});


// ==========================================
// DELETE
// ==========================================
$(document).on('click', '.deleteBtn', function(e) {
    e.preventDefault();

    let middleware_id = $(this).data('id');

    if (confirm("Are you sure to delete?")) {
        $.ajax({
            url: '/salary-middleware/delete/',
            method: 'POST',
            headers: { "X-CSRFToken": csrftoken },
            data: {
                'id': middleware_id,
            },
            success: function(response){

                if (response.status === 'success') {
                    alert(response.message || "✅ Remove successful!");
                    clearMiddlewareForm(false);
                    loadMiddleware();
                } else {
                    alert(response.message || "Error occurred");
                }

            },
            error: function(xhr){
                alert((xhr.responseJSON && xhr.responseJSON.message) || "Delete failed");
            }
        });
    }
});


// ==========================================
// CLEAR FORM
// ==========================================
function clearMiddlewareForm(clearEmployee = true) {

    $('#middlewareId').val('');
    $('#head_id').val('');
    $('#headSearch').val('');
    $('#amount').val('');
    $('#status').val('1');

    if (clearEmployee) {
        $('#emp_id').val('');
        $('#employeeSearch').val('');
        $('[id^="emp_"]').not('#emp_id').val('');
        $('#emp_photo').attr('src', '').hide();
        $('#emp_photo_empty').addClass('d-flex').show();
    }

    mode = "save";
    $('#saveBtn').text('Save in Middleware');
}

$(document).on('click', '#clearBtn', function(e) {
    e.preventDefault();

    clearMiddlewareForm(true);
    loadMiddleware();
});