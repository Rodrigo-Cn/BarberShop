function openEditModal(id, hour, typeId, clientId) {
    const form = document.getElementById("editScheduleForm");
    const baseUrl = form.dataset.baseUrl.replace("/0/", `/${id}/`);

    form.action = baseUrl;
    document.getElementById("editHour").value = hour;
    document.getElementById("editType").value = typeId;
    document.getElementById("editClientId").value = clientId;

    document.getElementById("editScheduleModal").classList.add("show");
}
create_barber_scheduling
function openScheduleModal(hour) {
    document.getElementById("scheduleHour").value = hour;
    document.getElementById("scheduleModal").classList.add("show");
}

function closeModal(id) {
    document.getElementById(id).classList.remove("show");
}