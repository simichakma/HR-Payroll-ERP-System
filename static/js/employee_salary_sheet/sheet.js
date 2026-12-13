// // ==========================================
// // EMPLOYEE SALARY SHEET
// // ==========================================

let monthNames = ['January', 'February', 'March', 'April', 'May', 'June',
                  'July', 'August', 'September', 'October', 'November', 'December'];


// ==========================================
// LOAD SALARY SHEET 
// ==========================================
function loadSalarySheet(month, year) {

    $.ajax({
        url: '/salary-sheet/preview/',
        method: 'GET',
        data: {
            month: month,
            year: year
        },
        dataType: 'json',

        success: function(response) {

            let salary_list = response.rows || [];

            $('#periodTitle').text('Salary of ' + monthNames[month - 1] + ' ' + year);

            let heads = [];

            $.each(salary_list, function(index, a) {
                $.each(a.components, function(i, c) {

                    let alreadyAdded = heads.some(function(h) {
                        return h.head_id == c.head_id;
                    });

                    let isOthers = String(c.head).toLowerCase() === 'others';

                    if (!alreadyAdded && !isOthers) {
                        heads.push({ head_id: c.head_id, head_name: c.head });
                    }
                });
            });

            let thead = `
                <th>Employee ID</th>
                <th>Name</th>
                <th>Department</th>
                <th>Designation</th>
            `;   

            $.each(heads, function(i, h) {
                thead += `<th>${h.head_name}</th>`;
            });

            thead += `
                <th>Others</th>
                <th>Total Salary</th>
                <th>Actions</th>
            `;   

            let tbody = '';

            let headTotals = {};    
            let othersTotal = 0;    
            let grandTotal = 0;     

            $.each(salary_list, function(index, a) {

                let amounts = {};
                let others = 0;   

                $.each(a.components, function(i, c) {

                    if (String(c.head).toLowerCase() === 'others') {
                        others = others + Number(c.amount);
                    } else {
                        amounts[c.head_id] = (amounts[c.head_id] || 0) + Number(c.amount);
                    }
                });

                tbody += `
                    <tr>
                        <td>${a.employee_id}</td>
                        <td>${a.name}</td>
                        <td>${a.department}</td>
                        <td>${a.designation}</td>
                `;  

                $.each(heads, function(i, h) {

                    let value = amounts[h.head_id] || 0;

                    tbody += `<td class="text-end">${value.toFixed(2)}</td>`;  

                    headTotals[h.head_id] = (headTotals[h.head_id] || 0) + value;
                });

                othersTotal += others;       
                grandTotal += Number(a.total);      

                tbody += `
                        <td class="text-end">${others.toFixed(2)}</td>
                        <td class="text-end">${Number(a.total).toFixed(2)}</td>

                        <td class="text-nowrap">
                            <button type="button"
                                class="btn btn-sm btn-warning sheetEditBtn"
                                data-emp_id="${a.employee_id || ''}"
                                data-name="${a.name || ''}">
                                Edit
                            </button>

                            <button type="button"
                                class="btn btn-sm btn-danger sheetDeleteBtn"
                                data-emp_id="${a.employee_id || ''}"
                                data-name="${a.name || ''}">
                                Delete
                            </button>

                            <button type="button"
                                class="btn btn-sm btn-info text-white sheetPreviewBtn"
                                data-emp_id="${a.employee_id || ''}">
                                Preview
                            </button>
                        </td>
                    </tr>
                `;   
            });

            if (salary_list.length > 0) {

                tbody += `
                    <tr class="table-secondary fw-bold">
                        <td colspan="4" class="text-end">Grand Total</td>
                `;

                $.each(heads, function(i, h) {
                    tbody += `<td class="text-end">${headTotals[h.head_id].toFixed(2)}</td>`;
                });

                tbody += `
                        <td class="text-end">${othersTotal.toFixed(2)}</td>
                        <td class="text-end">${grandTotal.toFixed(2)}</td>
                        <td></td>
                    </tr>
                `;
            }

            if (salary_list.length === 0) {
                tbody = `
                    <tr>
                        <td colspan="${heads.length + 7}" class="text-center">No Data Found for ${monthNames[month - 1]} ${year}</td>
                    </tr>
                `;   
            }

            $('#sheetHeaders').html(thead);
            $('#sheetRows').html(tbody);

            console.log("Records loaded:", salary_list.length);
        },

        error: function(xhr) {
            console.error("AJAX Error:", xhr.status, xhr.responseText);
            alert((xhr.responseJSON && xhr.responseJSON.message) || 'Failed to load salary sheet.');
        }
    });
}


// ==========================================
// CLEAR SALARY SHEET
// ==========================================
function clearSalarySheet() {

    $('#periodTitle').text('Salary Sheet');
    $('#sheetHeaders').html('');
    $('#sheetRows').html(`
        <tr>
            <td colspan="8" class="text-center text-muted">Select month and year, then click Preview.</td>
        </tr>
    `);
}


$(document).ready(function() {

    clearSalarySheet();

});


// ==========================================
// MONTH / YEAR BADLALE 
// ==========================================
$(document).on('change', '#salaryMonth, #salaryYear', function() {

    clearSalarySheet();
});


// ==========================================
// SALARY SLIP PREVIEW
// ==========================================
$(document).on('click', '.sheetPreviewBtn', function(e) {
    e.preventDefault();

    let emp_id = $(this).data('emp_id');
    let month = $('#salaryMonth').val();
    let year = $('#salaryYear').val();

    $.ajax({
        url: '/salary-sheet/slip/',
        method: 'GET',
        dataType: 'json',
        data: {
            'emp_id': emp_id,
            'month': month,
            'year': year
        },
        success: function(response) {

            let emp = response.employee;
            let details = response.details;
            let tbody = '';

            // title
            $('#slipTitle').text('Salary slip of ' + monthNames[month - 1] + ' ' + year);

            // photo (na thakle default)
            $('#slipPhoto')
                .attr('src', '/employee-personal-details/image/' + emp.employee_id + '/?t=' + Date.now())
                .on('error', function() {
                    $(this).attr('src', 'https://cdn-icons-png.flaticon.com/512/149/149071.png');
                });

            // details
            $('#slipEmpId').text(emp.employee_id);
            $('#slipName').text(emp.name);
            $('#slipDept').text(emp.department);
            $('#slipDesig').text(emp.designation);
            $('#slipPhone').text(emp.phone);
            $('#slipRef').text(emp.reference);

            // salary table
            $.each(details, function(index, d) {
                tbody += `
                    <tr>
                        <td>${index + 1}</td>
                        <td>${d.head_name}</td>
                        <td class="text-end">${Number(d.amount).toFixed(2)}</td>
                    </tr>
                `;
            });

            tbody += `
                <tr class="table-light fw-bold">
                    <td colspan="2" class="text-end">Total salary</td>
                    <td class="text-end">${Number(response.total).toFixed(2)}</td>
                </tr>
            `;

            $('#slipRows').html(tbody);

            $('#slipModal').modal('show');
        },

        error: function() {
            alert('Failed to load salary slip...');
        }
    });
});


// ==========================================
// PRINT SLIP
// ==========================================
$(document).on('click', '#printSlipBtn', function(e) {
    e.preventDefault();

    let slip = $('#slipArea').html();

    let win = window.open('', '', 'width=900,height=700');

    win.document.write(`
        <html>
        <head>
            <title>Salary Slip</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
        </head>
        <body class="p-4">${slip}</body>
        </html>
    `);

    win.document.close();

    win.onload = function() {
        win.print();
        win.close();
    };
});


// ==========================================
// PRINT REPORT (notun tab e PDF)
// ==========================================
$(document).on('click', '#printReportBtn', function(e) {
    e.preventDefault();

    let month = $('#salaryMonth').val();
    let year = $('#salaryYear').val();

    if (!month || !year) {
        alert("Please select salary month and year.");
        return;
    }

    let url = '/salary-sheet/report/pdf/';
    url += '?month=' + month;
    url += '&year=' + year;

    window.open(url, '_blank');
});


// ==========================================
// DOWNLOAD REPORT (PDF file namabe)
// ==========================================
$(document).on('click', '#downloadReportBtn', function(e) {
    e.preventDefault();

    let month = $('#salaryMonth').val();
    let year = $('#salaryYear').val();

    if (!month || !year) {
        alert("Please select salary month and year.");
        return;
    }

    let url = '/salary-sheet/report/pdf/';
    url += '?month=' + month;
    url += '&year=' + year;
    url += '&download=1';

    window.location.href = url;
});

// ==========================================
// PROCESS BUTTON
// ==========================================
$(document).on('click', '#processSalary', function(e) {
    e.preventDefault();

    let month = $('#salaryMonth').val();
    let year = $('#salaryYear').val();

    if (!month) {
        alert("Please select salary month.");
        return;
    }
    if (!year) {
        alert("Please select salary year.");
        return;
    }

    loadSalarySheet(month, year);
});


// ==========================================
// EDIT 
// ==========================================
$(document).on('click', '.sheetEditBtn', function(e) {
    e.preventDefault();

    let emp_id = $(this).data('emp_id');
    let name = $(this).data('name');
    let month = $('#salaryMonth').val();
    let year = $('#salaryYear').val();

    $('#editSalaryTitle').text('Edit Salary: ' + emp_id + ' - ' + name);

    $.ajax({
        url: '/salary-sheet/employee/',
        method: 'GET',
        dataType: 'json',
        data: {
            'emp_id': emp_id,
            'month': month,
            'year': year
        },
        success: function(response) {

            let salary_list = response.salary_list;
            let tbody = '';

            $.each(salary_list, function(index, s) {
                tbody += `
                    <tr>
                        <td>${s.head_name}</td>
                        <td>
                            <input type="number" step="0.01" min="0"
                                class="form-control form-control-sm editAmount"
                                data-id="${s.id}"
                                value="${s.amount}" />
                        </td>
                    </tr>
                `;
            });

            $('#editSalaryRows').html(tbody);

            $('#editSalaryModal').modal('show');
        },

        error: function() {
            alert('Failed to load employee salary...');
        }
    });
});


// ==========================================
// UPDATE 
// ==========================================
$(document).on('click', '#updateSalaryBtn', function(e) {
    e.preventDefault();

    let month = $('#salaryMonth').val();
    let year = $('#salaryYear').val();
    let token = $('input[name="csrfmiddlewaretoken"]').val();
    let salary_list = [];

    $('.editAmount').each(function() {
        salary_list.push({
            id: $(this).data('id'),
            amount: $(this).val()
        });
    });

    $.ajax({
        url: '/salary-sheet/update/',
        method: 'POST',
        headers: { "X-CSRFToken": token },
        data: {
            'salary_list': JSON.stringify(salary_list),
        },
        success: function(response) {
            alert("Updated successfull");
            $('#editSalaryModal').modal('hide');
            loadSalarySheet(month, year);
        },
        error: function() {
            alert("Failed to update salary");
        }
    });
});


// ==========================================
// DELETE
// ==========================================
$(document).on('click', '.sheetDeleteBtn', function(e) {
    e.preventDefault();

    let emp_id = $(this).data('emp_id');
    let name = $(this).data('name');
    let month = $('#salaryMonth').val();
    let year = $('#salaryYear').val();
    let token = $('input[name="csrfmiddlewaretoken"]').val();

    if (!confirm("Delete " + name + "'s salary for " + monthNames[month - 1] + " " + year + "?")) {
        return;
    }

    $.ajax({
        url: '/salary-sheet/remove/',
        method: 'POST',
        headers: { "X-CSRFToken": token },
        data: {
            'emp_id': emp_id,
            'month': month,
            'year': year,
        },
        success: function(response) {
            alert("Removed successfully");
            loadSalarySheet(month, year);
        },
        error: function() {
            alert("Failed to remove salary");
        }
    });
});