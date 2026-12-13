
function duplicationCheck_Middleware(callback) {
    let salary_month = $('#salaryMonth').val();
    let salary_year = $('#salaryYear').val();
    
    alert(salary_month);
    alert(salary_year);
    // return;

    $.ajax({
        url: '/salary-middleware/duplicate-check-salary-sheet/',
        method: 'GET',
        headers: {
            "X-CSRFToken": csrftoken
        },             
        data: {
            'salary_month': salary_month,
            'salary_year': salary_year,
            
        },           
        success: function(response) {

            // let get_data2 = response.get_data;

            if(response.duplicate_check_from_salary_table.length > 0){
                // alert("❌ This employee already has this salary head!");
                callback("duplicate");
                return;

            }
            else{
                callback("not_duplicate");
                return;
            }

        },
        error: function() {
            alert("Failed to save data.");
        }
    });


// $(document).ready(function () {

//     $('#saveBtn').click(function(e){
//         e.preventDefault();

//         let tran_main_head_id = $('#transactionmainheads').val();
//         let tran_method = $('#transaction_method').val();
//         let tran_group_id = $('#transactiongroups').val();
//         let tran_head = $('#tran_head').val();

//         // console.log(tran_main_head_id);
//         // alert(tran_main_head_id);

//         $.ajax({
//             url: '/transaction-heads/save-transaction-heads/',
//             method: 'POST',
//             headers: {
//                 "X-CSRFToken": csrftoken
//             },             
//             data: {
//                 'tran_main_head_id': tran_main_head_id,
//                 'tran_method': tran_method,
//                 'tran_group_id': tran_group_id,
//                 'tran_head': tran_head,
//             },           
//             success: function(response) {
//                 $('#transactionmainheads').trigger('change');
//                 $('#tran_head').val('');
//                 alert("Save successfull");

//             },
//             error: function() {
//                 alert("Failed to save data.");
//             }
//         });
//     });
// });

};