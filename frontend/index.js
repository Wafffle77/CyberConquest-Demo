(async ()=>{
    console.log("Hello, World!");
    const applyState = state => {
        document.querySelector(`input.crossing-guard-radio[name=crossingGuardBack][value="${state.crossing_guard_back}"]`).checked = true;
        document.querySelector(`input.crossing-guard-radio[name=crossingGuardFront][value="${state.crossing_guard_front}"]`).checked = true;
        document.querySelector(`input.traffic-light-radio[name=trafficLightBack][value=${state.traffic_light_back}]`).checked = true;
        document.querySelector(`input.traffic-light-radio[name=trafficLightFront][value=${state.traffic_light_front}]`).checked = true;
        document.querySelector("input.train-slider").value = state.train_speed;
        document.querySelector(`input.crane-radio[value=${state.crane_direction}]`).checked = true;
    };

    const refreshState = async () => {
        const resp = await fetch("/state");
        const state = await resp.json();
        applyState(state);
    };
    
    const put = async (url, req_body) => {
        const resp = await fetch(url, {
            method: "PUT",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(req_body)
        });
        const new_state = await resp.json();
        applyState(new_state);
    };

    const trafficLightRadioHandler = async event => {
        await put("/traffic_lights/"+event.target.name, {"color":event.target.value});
    };
    Array.from(document.querySelectorAll("input.traffic-light-radio")).forEach(e => e.addEventListener("change", trafficLightRadioHandler));

    const crossingGuardRadioHandler = async event => {
        await put("/crossing_guards/"+event.target.name, {"position":event.target.value});
    };
    Array.from(document.querySelectorAll("input.crossing-guard-radio")).forEach(e => e.addEventListener("change", crossingGuardRadioHandler));

    const craneRadioHandler = async event => {
        await put("/crane", {"crane_direction":event.target.value});
    };
    Array.from(document.querySelectorAll("input.crane-radio")).forEach(e => e.addEventListener("change", craneRadioHandler));

    const trainSliderHandler = async event => {
        await put("/train", {"train_speed":event.target.value});
    };
    Array.from(document.querySelectorAll("input.train-slider")).forEach(e => e.addEventListener("input", trainSliderHandler));

    await refreshState();
    setInterval(refreshState, 5000);
})();