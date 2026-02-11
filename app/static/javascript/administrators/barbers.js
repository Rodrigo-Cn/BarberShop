function openModal(id) {
    document.getElementById(id)?.classList.add('show');
}

function closeModal(id) {
    document.getElementById(id)?.classList.remove('show');
}

function openDeleteModal(userId, userName) {
    const form = document.getElementById('deleteUserForm');
    const text = document.getElementById('deleteUserText');

    if (!form || !text) return;

    form.action = `/users/${userId}/delete`;
    text.innerHTML =
        `Tem certeza que deseja excluir o barbeiro <strong>${userName}</strong>?`;

    openModal('deleteModal');
}

function openEditModal(id, username, name, email, phone, cpf) {
    const form = document.getElementById('editBarberForm');
    if (!form) return;

    document.getElementById('editUsername').value = username;
    document.getElementById('editName').value = name;
    document.getElementById('editEmail').value = email;
    document.getElementById('editPhone').value = phone;
    document.getElementById('editCpf').value = cpf;

    form.action = `/users/barber/${id}/update`;

    openModal('editModal');
}
