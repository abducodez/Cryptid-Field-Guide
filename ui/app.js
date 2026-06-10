// Custom frontend -> Gradio `discover` endpoint.
//
// Uses @gradio/client against the same Space that serves app.py. If you serve
// this static page via gr.Server, point SPACE_URL at the running app. The
// pipeline is unchanged; this only swaps the look (Off-Brand badge).
import { Client } from "https://cdn.jsdelivr.net/npm/@gradio/client/dist/index.min.js";

const SPACE_URL = window.location.origin; // same origin when served by the Space

const photoInput = document.getElementById("photo");
const preview = document.getElementById("preview");
const dropLabel = document.getElementById("dropzone-label");
const revealBtn = document.getElementById("reveal");
const statusEl = document.getElementById("status");
const cardSlot = document.getElementById("card-slot");
const grid = document.getElementById("bestiary-grid");

let selectedFile = null;
let client = null;

photoInput.addEventListener("change", () => {
  selectedFile = photoInput.files[0] || null;
  if (selectedFile) {
    preview.src = URL.createObjectURL(selectedFile);
    preview.hidden = false;
    dropLabel.hidden = true;
    revealBtn.disabled = false;
  }
});

revealBtn.addEventListener("click", async () => {
  if (!selectedFile) return;
  revealBtn.disabled = true;
  statusEl.textContent = "Consulting the field guide…";
  try {
    client = client || (await Client.connect(SPACE_URL));
    const result = await client.predict("/discover", {
      photo: selectedFile,
      session: null,
    });
    const [card] = result.data;
    renderCard(card);
    statusEl.textContent = "A new specimen has been catalogued.";
  } catch (err) {
    console.error(err);
    statusEl.textContent = "The spirit eluded us. Try again.";
  } finally {
    revealBtn.disabled = false;
  }
});

function renderCard(card) {
  const url = card?.url || card;
  cardSlot.innerHTML = `<img src="${url}" alt="field guide entry" />`;
  const thumb = document.createElement("img");
  thumb.src = url;
  grid.prepend(thumb);
}
