// Basic Client-side form validation and interactions

document.addEventListener('DOMContentLoaded', function() {
    console.log("College Management System Loaded");

    // Example: Flash message auto-hide
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.display = 'none';
        }, 5000);
    });

    // Basic form validation for admission form
    const admissionForm = document.querySelector('form[action="/admission"]');
    if (admissionForm) {
        admissionForm.addEventListener('submit', function(e) {
            const phone = document.getElementById('phone').value;
            if (phone.length < 10) {
                alert('Please enter a valid phone number');
                e.preventDefault();
            }
        });
    }
});
