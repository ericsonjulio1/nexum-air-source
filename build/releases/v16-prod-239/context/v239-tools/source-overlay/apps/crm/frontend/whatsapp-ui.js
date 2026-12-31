import { execFileSync } from 'child_process'
import fs from 'fs'
import path from 'path'

// The whatsapp release that CRM builds @whatsapp/ui from when the app is not beside CRM,
// as in the prebuilt assets. Bump it when CRM starts using code from a newer release, and
// raise the whatsapp range in pyproject.toml to match: the server must have what this UI calls.
const WHATSAPP_TAG = 'v1.9.0'

const sibling = path.resolve(import.meta.dirname, '../../whatsapp')
const pinned = path.resolve(
  import.meta.dirname,
  '.cache/whatsapp',
  WHATSAPP_TAG,
)

// The whatsapp app is optional on a site, so CRM always builds its WhatsApp screens and
// shows them only where the app is installed.
export function whatsappUISource() {
  const checkout = fs.existsSync(path.join(sibling, 'ui/src'))
    ? sibling
    : clonePinnedRelease()
  return path.join(checkout, 'ui/src')
}

// Nexum: the NexumAir build never reaches the network for this. The release vendors the ui/ tree of frappe/whatsapp
// v1.9.0 (commit 6b4ff4975101b38e407907dd907a3decc2a03e61, ui tree d3c80280ae586d62378f1a4ea8bbfa837460d7fb) at
// frontend/.cache/whatsapp/v1.9.0/ui as reviewed source-overlay files; without it the build stops instead of cloning.
function clonePinnedRelease() {
  if (!fs.existsSync(path.join(pinned, 'ui/src'))) {
    throw new Error(
      `NexumAir: the vendored @whatsapp/ui ${WHATSAPP_TAG} is missing at ${pinned}; it is never cloned in this build`,
    )
  }
  return pinned
}
