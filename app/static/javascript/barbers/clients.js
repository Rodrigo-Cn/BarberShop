function openModal(id) {
    document.getElementById(id).classList.add('show');
}

function closeModal(id) {
    document.getElementById(id).classList.remove('show');
}

function openDeleteModal(userId, userName) {
    const form = document.getElementById('deleteUserForm');
    const text = document.getElementById('deleteUserText');

    form.action = `/users/client/${userId}/delete`;
    text.innerHTML = `Tem certeza que deseja excluir o cliente <strong>${userName}</strong>?`;

    openModal('deleteModal');
}