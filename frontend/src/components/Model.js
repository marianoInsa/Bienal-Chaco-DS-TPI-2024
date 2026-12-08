"use client";
import "@google/model-viewer";

const Model = () => (
  <div id="card">
    <model-viewer

      src="/modelos3D/este.obj.glb"

      ios-src=""
      poster="/modelos3D/poster-este.svg"
      alt="Modelo 3D de escultura"
      shadow-intensity="2"
      camera-controls
      auto-rotate
      ar
    ></model-viewer>
  </div>
);

export default Model;
