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

function previewPhoto(event) {
    const img = document.getElementById('previewImg');
    if (!img || !event.target.files.length) return;

    const fileURL = URL.createObjectURL(event.target.files[0]);

    if (img.tagName === "IMG") {
        img.src = fileURL;
    } else {
        img.innerHTML = "";

        const newImg = document.createElement("img");
        newImg.src = fileURL;
        newImg.style.width = "90px";
        newImg.style.height = "90px";
        newImg.style.borderRadius = "50%";
        newImg.style.objectFit = "cover";

        img.appendChild(newImg);
    }
}
