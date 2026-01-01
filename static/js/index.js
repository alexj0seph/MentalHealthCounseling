document.addEventListener("DOMContentLoaded", function() {
    setTimeout(() => {
        const msgs = document.getElementsByClassName("messages");
        for (let i = 0; i < msgs.length; i++) {
            msgs[i].style.display = "none";
        }
    }, 5000);

    const confirms = document.querySelectorAll(".confirm");
    confirms.forEach(link => {
        link.addEventListener("click", (event) => {
            const confirmed = confirm("Are you sure?");
            if (!confirmed) {
                event.preventDefault();
            }
        });
    });

    const username = document.getElementById('id_username')
    const fn = document.getElementById('id_first_name')
    const ln = document.getElementById('id_last_name')
    const phone = document.getElementById('id_phone')
    if (username) {
        username.addEventListener('input', (e) => {
            let value = e.target.value.replace(/\d+/g, '').replace(/[^a-zA-Z]/gi, '');
            e.target.value = value;
        });
    }
    if (fn) {
        fn.addEventListener('input', (e) => {
            let value = e.target.value.replace(/\d+/g, '').replace(/[^a-zA-Z]/gi, '');
            e.target.value = value;
        });
    }
    if (ln) {
        ln.addEventListener('input', (e) => {
            let value = e.target.value.replace(/\d+/g, '').replace(/[^a-zA-Z]/gi, '');
            e.target.value = value;
        });
    }
    if (phone) {
        phone.addEventListener('input', (e) => {
            let value = e.target.value.replace(/[^0-9\s]/g, '');
            e.target.value = value;
        });
    }
});
