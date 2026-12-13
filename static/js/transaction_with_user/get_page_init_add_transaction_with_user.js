
function getInitData(){

    loadTransactionMainHeadsCombo(1, function () {
        selectedMainHead = $("#transactionmainheads").val() || selectFirstIfEmpty("#transactionmainheads");
                
        if (typeof loadTransactionWithMethodsCombo === "function") {
            loadTransactionWithMethodsCombo(0, function () {
                selectedWithMethod = $("#transaction_with_method").val() || selectFirstIfEmpty("#transaction_with_method");

                if (typeof loadTransactionWithCombo === "function") {
                    loadTransactionWithCombo("", function () {
                        selectedWith = $("#transaction_with").val() || selectFirstIfEmpty("#transaction_with");

                        if (typeof loadTransactionWithUserCombo === "function") {
                            loadTransactionWithUserCombo("", function () {
                                selectedSupplier = selectFirstNonEmpty("#transaction_with_user");
                                if (callback) callback();
                            });
                        } else if (callback) {
                            callback();
                        }
                    });
                } else if (callback) {
                    callback();
                }
            });
        } else if (callback) {
            callback();
        }
    });

}

$(document).ready(function () {

    getInitData();


});


