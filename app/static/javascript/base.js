document.addEventListener('DOMContentLoaded', function () {

    const userMenu = document.getElementById('userMenu');
    const dropdown = document.getElementById('userDropdown');
    const modal = document.getElementById('profileModal');

    if (!userMenu || !dropdown || !modal) return;

    userMenu.addEventListener('click', function (e) {
        e.stopPropagation();
        dropdown.classList.toggle('show');
    });

    window.openProfileModal = function (e) {
        e.stopPropagation();
        dropdown.classList.remove('show');
        modal.classList.add('show');
    };

    window.closeProfileModal = function () {
        modal.classList.remove('show');
    };

    window.addEventListener('click', function () {
        dropdown.classList.remove('show');
    });

});
