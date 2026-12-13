$(document).ready(function() {

    $(document).on('click', '#salaryProcessBtn', function(e){
        e.preventDefault();

        saveToSalarySheet();
    });

});

        // alert("salaryProcessBtn clicked");
        // let checkValue = "";
        // duplicationCheck_Middleware(function(result) {
        //     checkValue = result;
        //     if (checkValue === "duplicate") {
        //         alert("Duplicate entry found. Save operation aborted.");
        //         return;
        //     } else {
        //         alert("No duplicate found. Proceeding with save operation.");
        //         // Proceed with the save operation here
        //         saveToSalarySheet();
        //     }
        // });



function saveToSalarySheet() {
    let salary_month = $('#salaryMonth').val();
    let salary_year = $('#salaryYear').val();
    
    alert(salary_month);
    alert(salary_year);
    // return;

    $.ajax({
        url: '/salary-middleware/save-to-salary-sheet/',
        method: 'POST',
        headers: {
            "X-CSRFToken": csrftoken
        },             
        data: {
            'salary_month': salary_month,
            'salary_year': salary_year,            
        },           
        success: function(response) {
            alert("Are you sure to save Salary Process");
            alert("Saved successfull");
            loadSalary();
            clearSalaryForm();

        },
        error: function() {
            alert("Failed to save data.");
        }
    });
};