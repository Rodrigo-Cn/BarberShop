function openScheduleModal(hour) {
    document.getElementById("scheduleHour").value = hour;
    document.getElementById("scheduleModal").classList.add("show");
}

function openEditModal(id, hour, typeId) {
    const form = document.getElementById("editScheduleForm");
    form.action = `/schedulings/client/${id}/update`;

    document.getElementById("editHour").value = hour;
    document.getElementById("editType").value = typeId;

    document.getElementById("editScheduleModal").classList.add("show");
}

function closeModal(id) {
    document.getElementById(id).classList.remove("show");
}