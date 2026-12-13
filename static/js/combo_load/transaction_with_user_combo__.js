
function loadTransactionWithUserCombo(selected_id = null, callback = null) {

    let tran_main_head_id = $('#transactionmainheads').val();
    let tran_with_id = $('#transaction_with').val();

    let $select = $('#transaction_with_user');

    // Destroy Select2 before rebuilding the dropdown
    if ($select.hasClass('select2-hidden-accessible')) {
        $select.select2('destroy');
    }

    // Clear existing options
    $select.empty();
    $select.append(new Option('Select User', ''));

    $.ajax({
        url: '/combo_load/transaction-with-user-combo/',
        method: 'GET',

        data: {
            tran_main_head_id: tran_main_head_id,
            tran_with_id: tran_with_id
        },

        success: function(response) {

            let transaction_with_user_combo =
                response.transaction_with_user_combo || [];

            console.log('Transaction With ID:', tran_with_id);
            console.log('User Combo:', transaction_with_user_combo);

            // Add user options
            $.each(transaction_with_user_combo, function(index, e) {

                let option = new Option(
                    e.user_name || '',
                    e.id,
                    false,
                    false
                );

                option.dataset.phone = e.user_phone || '';
                option.dataset.address = e.address || '';
                option.dataset.gender = e.gender || '';

                $select.append(option);
            });

            // Initialize Select2 with column-style results
            $select.select2({
                width: '100%',
                placeholder: 'Select User',
                allowClear: true,

                templateResult: function(state) {

                    if (!state.id || !state.element) {
                        return state.text;
                    }

                    let option = state.element;

                    let $row = $('<div class="transaction-user-row"></div>');

                    $row.append($('<span>').text(state.text));
                    $row.append($('<span>').text(option.dataset.phone || ''));
                    $row.append($('<span>').text(option.dataset.address || ''));
                    $row.append($('<span>').text(option.dataset.gender || ''));

                    return $row;
                },

                templateSelection: function(state) {
                    return state.text || '';
                }
            });

            // Restore selected user
            $select.val(
                selected_id == null ? '' : String(selected_id)
            ).trigger('change.select2');

            // Execute callback only once
            if (typeof callback === 'function') {
                callback();
            }
        },

        error: function(xhr) {
            console.error(
                'Failed to load transaction users:',
                xhr.status,
                xhr.responseText
            );

            alert('Failed to load transaction with user');
        }
    });
}

$('#transaction_with').change(function(){

    loadTransactionWithUserCombo(0, function(){

    });

});

