# CABICAD installer demo — what it is and what it taught

From the two 2026-11-17 sessions.

## The demo

- A single-file HTML demo (Hebrew, RTL), published as a private artifact and kept at
  `prototypes/cabicad-installers/`: installer phone view, manager board, reject workflow,
  site-access check, and a sync log showing each action as a mock API call.
- The CABICAD integration is a mock layer (`/v1/installs/...`, `/v1/rejects`). The real API
  and cut-list export were never read; the log doubles as a proposed contract.
- The owner asked for no free-text inputs: every input is a chip, select or numeric field,
  and a reject's description is generated from the chosen fault code and location.
- Not built: crane selection, voice transcription, Monday sync, WhatsApp notifications.

## Gotchas

- A form control with `id="id"` or `name="id"` shadows `form.id`, so a check like
  `e.target.id === 'form-id'` silently fails on submit.
- A background re-render timer wipes open forms. Update the indicator in place.
- Overlay elements need an explicit `[hidden]{display:none}` rule; a stylesheet that sets
  `display` overrides the attribute.
- In a flex column with overflow, children need `flex-shrink:0`, or a horizontally
  scrolling tab row collapses to zero height.
