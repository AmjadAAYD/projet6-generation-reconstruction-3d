import { Viewer, SceneFormat, SceneRevealMode } from "@mkkellogg/gaussian-splats-3d";

const stage = document.querySelector("#stage");
const status = document.querySelector("#status");
const data = JSON.parse(document.querySelector("#model-data").textContent);
const buttons = [...document.querySelectorAll("[data-view]")];
const initial = data.views[0];

async function openViewer() {
    const viewer = new Viewer({
        rootElement: stage,
        sceneRevealMode: SceneRevealMode.Instant,
        cameraUp: initial.up,
        initialCameraPosition: initial.position,
        initialCameraLookAt: data.target,
        sphericalHarmonicsDegree: 1,
        sharedMemoryForWorkers: false,
        gpuAcceleratedSort: false,
    });
    const bytes = Uint8Array.from(atob(data.model), character => character.charCodeAt(0));
    const url = URL.createObjectURL(new Blob([bytes]));
    try {
        await viewer.addSplatScene(url, {
            format: SceneFormat.Ply,
            progressiveLoad: false,
            showLoadingUI: false,
        });
    } finally {
        URL.revokeObjectURL(url);
    }

    function frame(index) {
        const pose = data.views[index];
        viewer.camera.position.fromArray(pose.position);
        viewer.camera.fov = pose.fov;
        viewer.camera.updateProjectionMatrix();
        viewer.controls.target.fromArray(data.target);
        viewer.controls.update();
        buttons.forEach(button => button.setAttribute(
            "aria-pressed", String(Number(button.dataset.view) === index)
        ));
    }

    frame(0);
    for (const button of buttons) {
        button.disabled = false;
        button.addEventListener("click", () => frame(Number(button.dataset.view)));
    }
    viewer.start();
    status.textContent = "Glisser pour tourner. Molette pour zoomer.";
    document.documentElement.dataset.ready = "true";
}

openViewer().catch(error => {
    status.textContent = "Impossible de charger la scène. Ouvrez ce fichier dans Chrome ou Edge avec WebGL activé.";
    console.error(error);
});
