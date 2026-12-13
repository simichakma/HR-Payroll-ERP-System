
function loadTransactionMainHeadsCombo(selected_id = null, callback = null){

    $.ajax({
        url: '/transaction_main_heads/get-transaction-main-heads-combo/',
        method: 'GET',
        success: function(response){

            let transaction_main_heads_combo = response.transaction_main_heads_combo;
            // let $select = $('#transactionmainheads');
            let $select = $('#transactionmainheads, .transactionmainheads');

            $select.empty(); // Clear existing options

            $.each(transaction_main_heads_combo, function(index, e) {
                $select.append(`<option value="${e.id}">${e.name}</option>`);
            });

            $select.val(selected_id);

            if(callback){
                callback();
            }
        },
        error: function() {
            alert("Failed to load transaction main heads");
        }
    });
}

$(document).ready(function () {

    loadTransactionMainHeadsCombo(0, function(){
        
    });

});
