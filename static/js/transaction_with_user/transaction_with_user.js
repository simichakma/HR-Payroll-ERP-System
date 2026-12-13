
let currentPage = 1;
let loading = false;
let hasMoreData = true;
let loadVersion = 0;

const pageSize = 10;


function loadTransactionWithUser(reset = false) {

    let transactionmainheads_id = $('.transactionmainheads').val() || '';

    let searchWithUser = ($('#search_with_user').val() || '').trim();

    // Reset when searching or changing the main head
    if (reset) {
        loadVersion++;
        currentPage = 1;
        loading = false;
        hasMoreData = true;

        $('#transactionWithUserList').empty();
    }

    if (!transactionmainheads_id) {
        $('#transactionWithUserList').empty();
        return;
    }

    if (loading || !hasMoreData) return;

    loading = true;

    let page = currentPage;
    let thisVersion = loadVersion;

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

            // Ignore results from an older search
            if (thisVersion !== loadVersion) return;

            let transaction_with_list = response.transaction_with_list || [];

            if (transaction_with_list.length === 0) {
                hasMoreData = false;
                return;
            }

            let tbody = '';

            $.each(transaction_with_list, function(index, a) {

                tbody += `
                    <tr class="tranuser-row"
                        data-user-id="${a.user_id || ''}">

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
                        <td>${a.status ?? ''}</td>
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

            $('#transactionWithUserList').append(tbody);

            currentPage++;

            if (transaction_with_list.length < pageSize) {
                hasMoreData = false;
            }
        },

        error: function(xhr) {
            console.error(xhr.status, xhr.responseText);
        },

        complete: function() {
            if (thisVersion === loadVersion) {
                loading = false;
            }
        }
    });
}

$(document).ready(function() {

    loadTransactionMainHeadsCombo(1, function() {
        loadTransactionWithUser(true);
    });

});

$(document)
    .off('input.withUserSearch', '#search_with_user')
    .on('input.withUserSearch', '#search_with_user', function() {

        loadTransactionWithUser(true);

    });

$(document)
    .off('change.withUserMainHead', '.transactionmainheads')
    .on('change.withUserMainHead', '.transactionmainheads', function() {

        loadTransactionWithUser(true);

    });
    

