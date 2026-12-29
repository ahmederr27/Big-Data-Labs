const element = (id) => document.getElementById(id);
const formatNumber = new Intl.NumberFormat("fr-FR", { maximumFractionDigits: 2 });
const formatTime = new Intl.DateTimeFormat("fr-FR", {
  dateStyle: "medium", timeStyle: "medium", timeZone: "UTC",
});
const formatDate = (timestamp) => `${formatTime.format(timestamp * 1000)} UTC`;

function showStatus(state, label) {
  element("status").dataset.state = state;
  element("status").textContent = label;
}

function showMeasurements(measurements) {
  for (const field of ["temperature", "humidity", "battery"]) {
    element(field).textContent = measurements ? formatNumber.format(measurements[field]) : "—";
  }
  element("updated").textContent = measurements
    ? `Dernière mesure · ${formatDate(measurements.last_update)}`
    : "Dernière mesure indisponible";
}

function showAlerts(alerts, message) {
  const list = element("alert-list");
  const empty = element("alert-message");
  const items = alerts.map((alert) => {
    const item = document.createElement("li");
    const temperature = document.createElement("strong");
    temperature.textContent = `Température élevée · ${formatNumber.format(alert.temperature)} °C`;
    const time = document.createElement("time");
    time.dateTime = new Date(alert.timestamp * 1000).toISOString();
    time.textContent = formatDate(alert.timestamp);
    item.append(temperature, time);
    return item;
  });
  list.replaceChildren(...items);
  list.hidden = items.length === 0;
  empty.textContent = message;
  empty.hidden = items.length > 0;
}

async function refresh() {
  try {
    const response = await fetch("/api/sensor", { cache: "no-store" });
    if (!response.ok) throw new Error("API indisponible");
    const data = await response.json();
    element("sensor").textContent = data.sensor_id;
    showStatus(data.status, data.status === "online" ? "En ligne" : "Hors ligne");
    showMeasurements(data.measurements);
    showAlerts(data.alerts, "Aucune alerte enregistrée.");
    document.querySelector(".temperature").classList.toggle(
      "hot", data.measurements !== null && data.measurements.temperature > Number(element("alert-title").dataset.threshold),
    );
  } catch {
    showStatus("error", "Connexion indisponible");
    showMeasurements(null);
    showAlerts([], "Les alertes sont momentanément indisponibles.");
    document.querySelector(".temperature").classList.remove("hot");
  } finally {
    setTimeout(refresh, 2000);
  }
}

refresh();
