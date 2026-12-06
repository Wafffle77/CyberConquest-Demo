// TODO make async?
function put(url, body) {
    fetch(url, {
        method: "PUT",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(body)
    })
        .then(response => response.json())
        .then(data => console.log("new state:", data))
        .catch(error => console.error("error:", error));
}

// traffic lights
function setLight() {
    const front = document.querySelector('input[name="trafficLightFront"]:checked').value;
    const back = document.querySelector('input[name="trafficLightBack"]:checked').value;
    put("/traffic_lights", { traffic_lights: [front, back] });
}

// crossing guards
function setCrossing() {
    const front = document.querySelector('input[name="railroadCrossingFront"]:checked').value;
    const back = document.querySelector('input[name="railroadCrossingBack"]:checked').value;
    put("/crossing_guards", { crossing_guards: [front, back] });
}

// crane
function setCrane(direction) {
    put("/crane", { crane_direction: direction.value });
}

// train
function setTrainSpeed(slider) {
    put("/train", { train_speed: slider.value });
}
