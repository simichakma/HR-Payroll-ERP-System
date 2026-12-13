
let currentPage = 1;
let loading = false;
let hasMoreData = true;

const pageSize = 10;

function loadTransactionWithUser(reset = false) {

    let transactionmainheads_id = $('.transactionmainheads').val() || '';
    const searchWithUser = ($('#search_with_user').val() || '').trim();

    // Reset the list when needed
    if (reset) {
        currentPage = 1;
        hasMoreData = true;
        $('#transactionWithUserList').empty();
    }

    if (loading || !hasMoreData) return;

    loading = true;

    let page = currentPage;

    $.ajax({
        url: '/load-transaction-with-user/',
        method: 'GET',
        dataType: 'json',

        data: {
            page: page,
            limit: pageSize,
            transactionmainheads_id: transactionmainheads_id,
            search: searchWithUser
        },

        success: function(response) {

            let transaction_with_list =
                response.transaction_with_list || [];

            if (transaction_with_list.length === 0) {
                hasMoreData = false;
                return;
            }

            let tbody = '';

            $.each(transaction_with_list, function(index, a) {
                tbody += `
                    <tr class="tranuser-row"
                    data-user-id="${a.user_id}">
                       <td>${((page - 1) * pageSize) + index + 1}</td>
                        <td>${a.transaction_main_head_id || ''}</td>
                        <td>${a.transaction_main_head_name || ''}</td>
                        <td>${a.transaction_method || ''}</td>
                        <td>${a.transaction_with || ''}</td>
                        <td>${a.transaction_with_name || ''}</td>
                        <td>${a.user_id || ''}</td>
                        <td>${a.user_name || ''}</td>
                        <td>${a.gender || ''}</td>
                        <td>${a.user_phone || ''}</td>
                        <td>${a.address || ''}</td>
                        <td>${a.status || ''}</td>
                        <td>
                            <button type="button"
                                class="btn btn-sm btn-warning editBtn"                                
                                data-user-id="${a.user_id}">
                                Edit
                            </button>

                            <button type="button"
                                class="btn btn-sm btn-danger deleteBtn"
                                data-user-id="${a.user_id}">
                                Delete
                            </button>
                        </td>
                    </tr>
                `;
            });

            // Append new rows; don't remove previous rows
            $('#transactionWithUserList').append(tbody);

            currentPage++;

            if (transaction_with_list.length < pageSize) {
                hasMoreData = false;
            }
        },

        error: function(xhr) {
            console.error(xhr.status, xhr.responseText);
            alert('Failed to load transaction with user list.');
        },

        complete: function() {
            loading = false;
        }
    });
}


// Load the next 10 rows when scrolling near the bottom
$('#transactionWithUserScroll')
    .off('scroll.transactionWithUser')
    .on('scroll.transactionWithUser', function() {

        if (
            this.scrollTop + this.clientHeight
            >= this.scrollHeight - 50
        ) {
            loadTransactionWithUser();
        }
    });




$(document).ready(function() {

    if (window.__PAGE_INIT_LOADING) {
        return;
    }

    loadTransactionMainHeadsCombo(1, function () {

    });

    loadTransactionWithUser();

})

$(document)
    .off('change.mainHead', '#transactionmainheads')
    .on('change.mainHead', '#transactionmainheads', function() {
        loadTransactionWithMethodsCombo();
    });

$(document)
    .off('change.tranMainHeadClass', '.transactionmainheads')
    .on('change.tranMainHeadClass', '.transactionmainheads', function() {

        loadTransactionWithUser();
    });

$(document)
    .off('change.tranWithMethod', '#transaction_with_method')
    .on('change.tranWithMethod', '#transaction_with_method', function() {
        
        loadTransactionWithCombo();
    });



let mode = "save";   // 👈 GLOBAL

$(document).on('click', '#saveBtn', function(e){
    e.preventDefault();

    let tran_main_head_id = $('#transactionmainheads').val();
    let tran_with_method = $('#transaction_with_method').val();
    let tran_with = $('#transaction_with').val();
    let tran_user = $('#tran_user').val();   

    if (!tran_main_head_id) {
        alert("Please select transaction head.");
        return;
    }
    if (!tran_with_method) {
        alert("Please select transaction method.");
        return;
    }
    if (!tran_with) {
        alert("Please enter transaction with user name.");
        return;
    }
    // alert(mode);
    // return;
    if(mode === 'save') {
        $.ajax({
            url: '/save-transaction-with-user/',
            method: 'POST',
            headers: { "X-CSRFToken": csrftoken },
            data: {
                'transactionmainheads_id': transactionmainheads_id,
                'tran_method': tran_method,
                // 'tran_with_id': tran_with_id,
                'tran_with': tran_with,
            },
            success: function(response){
                alert("Saved successfull");
                loadTransactionWith();
                $('#tran_with_id').val('');
                $('#tran_with').val('');
            }
        });
    } else if(mode === 'update') {
        $.ajax({
            url: '/update-transaction-with-user/',
            method: 'POST',
            headers: { "X-CSRFToken": csrftoken },
            data: {
                'transactionmainheads_id': transactionmainheads_id,
                'tran_method': tran_method,
                'tran_with_id': tran_with_id,
                'tran_with': tran_with,
            },
            success: function(response){
                alert("Updated successfull");
                loadTransactionWith();
                $('#tran_with_id').val('');
                $('#tran_with').val('');
                mode = "save";
                $('#saveBtn').text('Save Account Group');
            }
        });            
    }

});


$(document).on('click', '.editBtn', function(e) {
    e.preventDefault();
  
    $("#transactionmainheads").val($(this).data('tran_type'));
    $("#tran_with_id").val($(this).data('id'));
    let tran_with_id = $(this).data('id');

    $.ajax({
        url: '/transaction-with-user-fetch-data/',
        method: 'GET',
        data: {'tran_with_id': tran_with_id},
        dataType: 'json',
        success: function(response) { 
            if (response.data.length > 0) {
                $("#tran_with").val(response.data[0].name);
                $("#tran_method").val(response.data[0].method);

            }

            mode = "update";
            $('#saveBtn').text('Update');
        }
    })
})

$(document).on('click', '.deleteBtn', function(e) {
    e.preventDefault();
 
    let tran_with_id = $(this).data('id');

    // alert(tran_with_id);
    // return;        

    if (confirm("Are you sure to delete?")) {
        $.ajax({
            url: '/delete-transaction-with-user/',
            method: 'POST',
            headers: { "X-CSRFToken": csrftoken },
            data: {
                'tran_with_id': tran_with_id,
            },
            success: function(response){

                if (response.status === 'remove') {
                    alert(response.message || "✅ Remove successful!");
                    loadTransactionWith();
                    $('#tran_with_id').val('');
                    $('#tran_with').val('');
                } else {
                    alert(response.message || "Error occurred");
                }

            },
            // error: function(){
            //     alert("Delete failed");
            // }        
        });
    }
});