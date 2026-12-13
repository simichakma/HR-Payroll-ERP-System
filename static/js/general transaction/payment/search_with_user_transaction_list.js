
let currentPage_2 = 1;
let loading_2 = false;
let hasMoreData_2 = true;

const pageSize_2 = 10;

function loadTransactionWithUserTransactionList(reset = false) {    

    let user_id = ($('#guest_id').val() || '').trim();

    alert(user_id);
    // return;

    // Reset the list when needed
    if (reset) {
        currentPage_2 = 1;
        hasMoreData_2 = true;
        $('#paymentListTableBody-2').empty();
    }

    if (loading_2 || !hasMoreData_2) return;

    loading_2 = true;

    let page = currentPage_2;

    $.ajax({
        url: '/general/load-transaction-with-user-transaction-list/',
        method: 'GET',
        dataType: 'json',
        data: {
            page: page,
            limit: pageSize_2,
            user_id: user_id
        },

        success: function(response) {

            let transaction_with_user_list =
                response.transaction_with_user_list || [];

            if (transaction_with_user_list.length === 0) {
                hasMoreData_2 = false;
                return;
            }

            let tbody = '';

            $.each(transaction_with_user_list, function(index, a) {

                tbody += `
                    <tr class="tranwith-row"
                        data-tran_id="${a.tran_id || ''}"
                        data-tran_type="${a.tran_type || ''}"
                        data-tran_name="${a.type_name || ''}">

                        <td>${((page - 1) * pageSize_2) + index + 1}</td>
                        <td>${a.tran_id || ''}</td>
                        <td>${a.tran_date || ''}</td>
                        <td>${a.tran_type || ''}</td>
                        <td>${a.type_name || ''}</td>
                        <td>${a.tran_user_id || ''}</td>
                        <td>${a.user_name || ''}</td>
                        <td>${a.tran_head_id || ''}</td>
                        <td>${a.tran_head_name || ''}</td>
                        <td>${a.quantity_receive || ''}</td>
                        <td>${a.quantity_issue || ''}</td>
                        <td>${a.quantity_return || ''}</td>
                        <td>${a.cp || ''}</td>
                        <td>${a.tot_amount || ''}</td>
                        <td>${''}</td>
                        <td>
                            <button type="button"
                                class="btn btn-sm btn-warning editBtn"
                                data-tran_id="${a.tran_id || ''}">
                                Edit
                            </button>

                            <button type="button"
                                class="btn btn-sm btn-danger deleteBtn"
                                data-tran_id="${a.tran_id || ''}">
                                Delete
                            </button>
                        </td>
                    </tr>
                `;
            });

            // Append new rows; don't remove previous rows
            $('#paymentListTableBody-2').append(tbody);

            currentPage_2++;

            if (transaction_with_user_list.length < pageSize_2) {
                hasMoreData_2 = false;
            }
        },

        error: function(xhr, status, error) {

            console.error("HTTP Status:", xhr.status);
            console.error("AJAX Status:", status);
            console.error("Error:", error);
            console.error("Server Response:", xhr.responseText);

            alert(
                "Failed to load transaction list.\n" +
                "HTTP Status: " + xhr.status +
                "\nCheck the browser Console and Django terminal."
            );
        },

        complete: function() {
            loading_2 = false;
        }
    });
}


// Load the next 10 rows when scrolling near the bottom
$('#transactionWithUserScroll-2')
    .off('scroll.transactionWithUser')
    .on('scroll.transactionWithUser', function() {

        if (
            this.scrollTop + this.clientHeight >= this.scrollHeight - 50
        ) {
            loadTransactionWithUserTransactionList();
        }
    });

// $(document).ready(function() {

//     if (window.__PAGE_INIT_LOADING) {
//         return;
//     }

//     loadTransactionWithUserTransactionList();

// })

// ====================================
// Click a user row
// ====================================

// $(document)
//     .off('click.withUsers', '#tableSearchWithUser .tranwith-row')
//     .on('click.withUsers', '#tableSearchWithUser .tranwith-row', function() {

//         // currentIndex = Number($(this).attr('data-index'));

//         // updateHighlight();

//         $('#guest_id').val($(this).attr('data-user-id') || '');
//         $('#guest_name').val($(this).attr('data-user-name') || '');
//         $('#mobile').val($(this).attr('data-user-phone') || '');

//         // alert("Loading");
//         loadTransactionWithUserTransactionList();
//     });
