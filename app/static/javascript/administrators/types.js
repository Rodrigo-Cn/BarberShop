function openModal(id) {
    document.getElementById(id).classList.add('show');
}

function closeModal(id) {
    document.getElementById(id).classList.remove('show');
}

function openDeleteModal(serviceId, serviceName) {
    const form = document.getElementById('deleteServiceForm');
    const text = document.getElementById('deleteServiceText');

    form.action = `/schedulings/type/${serviceId}/delete`;
    text.innerHTML =
        `Tem certeza que deseja excluir o serviço <strong>${serviceName}</strong>?`;

    openModal('deleteServiceModal');
}

function openEditServiceModal(id, name, value, time) {
    document.getElementById('editServiceName').value = name;
    document.getElementById('editServiceValue').value = value;
    document.getElementById('editServiceTime').value = time;

    document.getElementById('editServiceForm').action =
        `/schedulings/type/${id}/update`;

    openModal('editServiceModal');
}