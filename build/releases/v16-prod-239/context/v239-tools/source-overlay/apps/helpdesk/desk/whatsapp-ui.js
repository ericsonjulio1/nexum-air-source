import { execFileSync } from "child_process";
import fs from "fs";
import path from "path";

// The oldest whatsapp Helpdesk works with, from pyproject.toml's optional-frappe-dependencies;
// Frappe Cloud checks an installed whatsapp against it. A -dev minimum means whatsapp develop.
const WHATSAPP_REF = minimumWhatsAppRef();
const ON_BRANCH = !WHATSAPP_REF.startsWith("v");

const sibling = path.resolve(import.meta.dirname, "../../whatsapp");
const pinned = path.resolve(
  import.meta.dirname,
  ".cache/whatsapp",
  WHATSAPP_REF
);

// The whatsapp app is optional on a site, so Helpdesk always builds its WhatsApp screens and
// shows them only where the app is installed.
export function whatsappUISource() {
  const checkout = fs.existsSync(path.join(sibling, "ui/src"))
    ? sibling
    : clonePinnedRelease();
  return path.join(checkout, "ui/src");
}

// Nexum: the NexumAir build never reaches the network for this. The release vendors the ui/ tree of frappe/whatsapp
// v1.9.0 (commit 6b4ff4975101b38e407907dd907a3decc2a03e61, ui tree d3c80280ae586d62378f1a4ea8bbfa837460d7fb) at
// desk/.cache/whatsapp/v1.9.0/ui as reviewed source-overlay files; without it the build stops instead of cloning.
function clonePinnedRelease() {
  if (ON_BRANCH || !fs.existsSync(path.join(pinned, "ui/src"))) {
    throw new Error(
      `NexumAir: the vendored @whatsapp/ui ${WHATSAPP_REF} is missing at ${pinned}; it is never cloned in this build`
    );
  }
  return pinned;
}

function minimumWhatsAppRef() {
  const pyproject = fs.readFileSync(
    path.resolve(import.meta.dirname, "../pyproject.toml"),
    "utf8"
  );
  const minimum = pyproject.match(
    /^\[tool\.bench\.optional-frappe-dependencies\][^[]*?^whatsapp\s*=\s*"[^"]*>=\s*([\d.]+(-dev)?)/ms
  );
  if (!minimum) {
    throw new Error("pyproject.toml names no minimum whatsapp version");
  }
  return minimum[2] ? "develop" : `v${minimum[1]}`;
}
