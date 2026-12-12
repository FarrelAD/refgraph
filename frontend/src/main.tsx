import { render } from "preact";
import { App } from "./App";
import { loadGraphData } from "./data";
import "./styles/tokens.css";
import "./styles/components.css";
import "./styles/views.css";

const root = document.getElementById("app");
if (root) {
  render(<App doc={loadGraphData()} />, root);
}
