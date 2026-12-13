// --- Dynamic Pagination & State Engine Global Trackers ---
let currentPage = 1;
let loading = false;
let hasMoreData = true;

function loadTransactionCategory() {
    let transactionmainheads_id = $('.transactionmainheads').val() || '';
    let search_category = $('#search_category').val() || '';
    // alert(transactionmainheads_id);
    // alert(search_category);

    // if (!transactionmainheads_id) {
    //     $('#categoryTableBody').empty();
    //     return;
    // }

    $.ajax({
        url: '/transaction-category/load-transaction-category/', // 💡 Absolute path set kora hoyeche fix er jonno
        method: 'GET',
        data: {
            transactionmainheads_id: transactionmainheads_id,
            search_category: search_category,
        },        
        dataType: 'json',

        success: function(response) {
            let transaction_category_list = response.transaction_category_list;
            let tbody = '';

            $.each(transaction_category_list, function(index, a) {
                tbody += `
                    <tr class="trancategory-row"
                        data-tran_main_head_id="${a.tran_main_head_id}"
                        data-group_id="${a.group_id}"
                        data-id="${a.id}"
                        data-name="${a.name}"
                        data-status="${a.status}">

                        <td>${index + 1}</td>
                        <td>${a.tran_main_head_id}</td>
                        <td>${a.group_id}</td>
                        <td>${a.name}</td>
                        <td>${a.status}</td>
                        <td>
                            <button class="btn btn-sm btn-warning editBtn"
                                data-id="${a.id}"
                                data-main_head_id="${a.tran_main_head_id}"
                                data-group_id="${a.group_id}"
                                data-cat_name="${a.name}">
                                Edit
                            </button>

                            <button class="btn btn-sm btn-danger deleteBtn"
                                data-id="${a.id}">
                                Delete
                            </button>
                        </td>
                    </tr>
                `;
            });

            $('#categoryTableBody').html(tbody);
        },

        error: function(xhr, status, error) {
        console.log("Status:", xhr.status);
        console.log("Error:", error);
        console.log("Response:", xhr.responseText);
    }
    });
}

$(document).ready(function() {

    // loadTransactionMainHeadsCombo(0, function() {        

    // });

    // alert("Loading");
    loadTransactionCategory();


    $("#search_category").on("input", function () {

        currentPage = 1;
        hasMoreData = true;

        $('#categoryTableBody').html('');

        loadTransactionCategory(currentPage);
    })

});

$(document)
    .off('change.tranMainHead', '.transactionmainheads')
    .on('change.tranMainHead', '.transactionmainheads', function() {

        loadTransactionCategory();
    });


// Open the category modal when Enter is pressed
$(document)
    .off('keydown.categoryModal', '#search_category_main')
    .on('keydown.categoryModal', '#search_category_main', function(e) {

        if (e.key !== 'Enter') return;

        e.preventDefault();

        // // Copy main-head options into the modal dropdown
        // let $source = $('#transactionmainheads');
        // let $modalHead = $('#addModal .transactionmainheads');

        // $modalHead.empty();
        // $modalHead.append($source.find('option').clone());
        // $modalHead.val($source.val() || '');

        // Copy the search text
        $('#search_category').val(
            ($(this).val() || '').trim()
        );

        // Open the modal
        let modalElement = document.getElementById('addModal');

        bootstrap.Modal.getOrCreateInstance(modalElement).show();
    });


// When the modal opens
$('#addModal')
    .off('shown.bs.modal.categoryModal')
    .on('shown.bs.modal.categoryModal', function() {

        $('#search_category').trigger('focus');

        loadTransactionCategory();
    });


let categoryCurrentIndex = -1;

$(document)
    .off('keydown.categoryNavigation', '#search_category')
    .on('keydown.categoryNavigation', '#search_category', function(e) {

        // Select only rows that contain an Edit button
        let $rows = $('#categoryTableBody tr').has('.editBtn');

        if ($rows.length === 0) return;

        // Press Enter to execute Edit
        if (e.key === 'Enter') {
            e.preventDefault();
            e.stopPropagation();

            if (categoryCurrentIndex < 0 ||
                categoryCurrentIndex >= $rows.length) {
                categoryCurrentIndex = 0;
            }

            let $editBtn = $rows.eq(categoryCurrentIndex)
                               .find('.editBtn')
                               .first();

            if ($editBtn.length) {

                const modalElement =
                    document.getElementById('categoryModal');

                // Restore focus after the modal closes
                if (modalElement) {
                    $(modalElement).one('hidden.bs.modal', function() {
                        $('#category_name_main').trigger('focus');
                    });
                }

                // Execute your existing editBtn handler
                $editBtn.trigger('click');

                // Close the modal (Bootstrap 5)
                if (modalElement) {
                    bootstrap.Modal
                        .getOrCreateInstance(modalElement)
                        .hide();
                }
            }

            return;
        }

        if (e.key !== 'ArrowDown' && e.key !== 'ArrowUp') {
            return;
        }

        e.preventDefault();

        if (e.key === 'ArrowDown' &&
            categoryCurrentIndex < $rows.length - 1) {
            categoryCurrentIndex++;
        }

        if (e.key === 'ArrowUp' &&
            categoryCurrentIndex > 0) {
            categoryCurrentIndex--;
        }

        // Highlight the current row
        $rows.removeClass('table-active');

        let $currentRow = $rows.eq(categoryCurrentIndex);
        $currentRow.addClass('table-active');

        // Scroll the highlighted row into view
        if ($currentRow.length) {
            $currentRow[0].scrollIntoView({
                block: 'nearest'
            });
        }
    });

// Reset the highlighted row when the search text changes
$(document)
    .off('input.categoryNavigation', '#search_category')
    .on('input.categoryNavigation', '#search_category', function() {

        categoryCurrentIndex = -1;
        $('#categoryTableBody tr').removeClass('table-active');
    });    



let mode = "save";   // 👈 GLOBAL MODE CONTROL

// --- 4. Form Submission Logic Setup (Save/Update Action Cycle) ---
$(document).on('click', '#saveBtn', function(e){
    e.preventDefault();

    let category_id = $('#category_id').val();   // FIX: previously commented out -> was undefined
    let tran_main_head_id = $('#transactionmainheads').val();
    let tran_group_id = $('#tran_group').val();

    let tran_category_name = $('#category_name').val().trim();

    // Standard Front-end field validation
    if(!tran_main_head_id || !tran_group_id || !tran_category_name) {
        alert("Please fill all required fields!");
        return;
    }

    let saveButton = $('#saveBtn');

    // Dynamic CRUD Path Switching based on Global Mode State
    if(mode === 'save') {
        saveButton.prop('disabled', true).html('⏳ Saving Data...');
        
        $.ajax({
            url: 'save/', // Relative path hook matching Django routing
            method: 'POST',
            headers: { "X-CSRFToken": csrftoken },      

            data: {
                'tran_main_head_id': tran_main_head_id,
                'tran_group_id': tran_group_id,
                'tran_category_name': tran_category_name,
            },           

            success: function(response) {

                saveButton
                    .prop('disabled', false)
                    .html('💾 Save Category');

                if(response.status === 'success' || response.success) {

                    alert("Save successful");
                    
                    // Input elements data state clear
                    // $('#category_id').val('');
                    $('#category_name').val('');
                    
                    // Table content refresh matching sequence behavior
                    loadTransactionCategory();

                } else {

                    alert("Error: " + response.message);

                }
            },

            error: function() {

                saveButton
                    .prop('disabled', false)
                    .html('💾 Save Category');

                alert("Failed to save data.");

            }
        });
    } 

    else if(mode === 'update') {

        saveButton
            .prop('disabled', true)
            .html('⏳ Updating Data...');

        $.ajax({

            url: 'update/', // Relative update path integration
            method: 'POST',
            headers: { "X-CSRFToken": csrftoken },

            data: {
                'category_id' : category_id,
                'tran_category_name': tran_category_name,         
            },

            success: function(response){

                saveButton.prop('disabled', false);

                if (response.status === 'success' || response.success) {

                    alert(response.message || "Update successful");
                    
                    // Clean values and reset engine state variables back to standard
                    $('#category_id').val('');
                    $('#category_name').val('');
                    
                    mode = "save";

                    saveButton
                        .html('💾 Save Category')
                        .removeClass('btn-success')
                        .addClass('btn-primary');
                    
                    // Refresh grid layout starting back from first page index
                    loadTransactionCategory();

                } else {

                    alert(response.message || "Error occurred");

                }
            },

            error: function() {

                saveButton
                    .prop('disabled', false)
                    .html('🔄 Update Category');

                alert("Failed to update data.");

            }
        });            
    }
});
    // --- Action Event Delegations: Edit & Delete Interface Hooks ---
    
    // Edit Click Operation Hook (Loads UI controls and changes Global Mode flag)
    $(document).on('click', '.editBtn', function(e) {
        e.preventDefault();
      
        // alert("Loading...");

        let targetId = $(this).data('id');
        let mainHeadId = $(this).data('main_head_id');
        let groupId = $(this).data('group_id');
        let catName = $(this).data('cat_name');

        $("#category_id").val(targetId);
        $("#category_name").val(catName);
        $("#transactionmainheads").val(mainHeadId);

        // loadTransactionGroupComboOnMainHead(groupId, function(){
        //     $('#tran_group').val(groupId);
        // });

        mode = "update"; // Switching system state indicator
        // $('#saveBtn').html('🔄 Update').removeClass('btn-primary').addClass('btn-success');
        $('#saveBtn').text('Update');
        
        // $('html, body').animate({ scrollTop: $('#category_name').offset().top - 150 }, 300);




        // Close the modal
        const modalElement = document.getElementById('addModal');

        if (modalElement) {
            $(modalElement).one('hidden.bs.modal', function() {
                $('#category_name_main').trigger('focus');
            });

            bootstrap.Modal.getOrCreateInstance(modalElement).hide();
        }


        // const modalElement = document.getElementById('addModal');        

        // if (modalElement) {
        //     bootstrap.Modal.getOrCreateInstance(modalElement).hide();
        // }


    });

    // Delete Click Operation Hook
    $(document).on('click', '.deleteBtn', function() {
        let targetId = $(this).data('id');
        if(confirm("Are you sure you want to delete this transaction category item?")) {
            $.ajax({
                url: '/transaction-category/delete/', // 💡 Absolute path set kora hoyeche fix er jonno
                type: 'POST',
                headers: { "X-CSRFToken": csrftoken },
                data: { 'id': targetId },
                dataType: 'json',
                success: function(response) {
                    if(response.status === 'success' || response.success) { // 💡 Django context logic fixed
                        alert("Category item deleted successfully.");
                        loadTransactionCategory(); // reload layout setup
                    } else {
                        alert(response.message || "Failed to delete record.");
                    }
                },
                error: function() {
                    alert("Error connection loss on resource truncation.");
                }
            });
        }
    });

    $(document).on('click', '#cancelBtn', function(e) {
        e.preventDefault();

        $('#category_id').val('');
        $("#transactionmainheads").val('');
        $("#transaction_method").val('');
        $("#tran_group").val('');
        $("#category_name").val('');
        mode = "save";
        $('#saveBtn').text('Save');

    });

    // Infinite Table Scroll Dynamic Paginated Loader Hook
    $('.table-responsive').on('scroll', function() {
        if ($(this).scrollTop() + $(this).innerHeight() >= $(this)[0].scrollHeight - 10) {
            if (!loading && hasMoreData) {
            loadTransactionCategory();  }
        }
    });


// --- Helper Initialization & Dynamic Database Fetch Scripts Section ---

// function getInitDataOnMainHead(){
//     // Main Heads pipeline structure fetch
//     if (typeof loadTransactionMainHeadsCombo === "function") {
//         loadTransactionMainHeadsCombo(1, function(){
//             $('#transactionmainheads').prop('selectedIndex', 0); // Initial index load configuration
//             loadTransactionGroupComboOnMainHead(null, function(){
//                 $('#tran_group').prop('selectedIndex', 0);
//             });

//             // Automatically clone Main Heads to Filter dropdown to solve empty filter screen
//             let filterSelect = $('#tableFilterMainHead');
//             filterSelect.find('option:not(:first)').remove(); // Keep only "All Main Heads"
//             $('#transactionmainheads option').each(function(){
//                 if($(this).val() !== "") {
//                     filterSelect.append(`<option value="${$(this).val()}">${$(this).text()}</option>`);
//                 }
//             });
//         });
//     }
// }


