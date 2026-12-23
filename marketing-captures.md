# Website copy and screenshots for the next UI release

## Lead

**A coding workspace for Windows.**

Give Agent_b a project folder and ask it to edit code or run tests. Inspect the steps in chat and return to the conversation later.

Use **Download for Windows** for the primary action and **Release notes** for the secondary action.

## Three product shots

Use one fictional project throughout. A small delivery dashboard with a CSV export makes the examples easy to follow. Capture select moments from real interactions in a clean demo profile. Final captions and alt text must describe what is actually visible.

| Placement | Moment to capture | Draft caption | Draft alt text |
| --- | --- | --- | --- |
| Homepage hero | Ask “Fix the CSV export so it keeps rows with zero deliveries. Run its test.” Capture the completed reply with the passing test and enough of the surrounding chat to identify the app. | Fix the export and check the result in the same conversation. | Agent_b chat showing the CSV export fix and its passing regression test. |
| Beside the project workflow | Expand the test step from that run. Keep the command and its result readable at the website's actual display size. | Open a step to see the command Agent_b ran and how it finished. | Expanded test step showing the command and result for the CSV export. |
| Beside the file workflow | In the revised chat UI, request a weekly delivery summary as a CSV. Capture the answer and the resulting file card together. | Ask for a file and find it beneath the answer. | Agent_b reply with the weekly delivery summary attached as a CSV file. |

If the release also ships inline data views, capture a fourth optional detail from a separate synthetic dataset. Show an actual grouped result with its expanded rows. Write its caption only after checking the shipping behavior and documentation.

## Capture handoff

Capture owner: website marketing worker. Trigger: the first public Windows build containing the revised chat and delivered-file UI. At brief preparation the public installer resolved to v1.60.125, and the product worker still had those UI items queued. The current homepage image is labeled September 2026. Final captures remain pending.

1. Select the public Windows release containing the revised chat creation and delivered-file UI. Verify the tag and release notes in the product repository. Confirm the chosen build displays those screens.
2. Use an isolated temporary profile and demo workspace. The product repository's `tests/ui-harness.mjs` and `tests/capture-screens.mjs` show how to launch an isolated UI. Run the scenarios in the release UI, retain original PNGs and record the tag, viewport, scaling and scenario for each. Use fictional names and data throughout.
3. Capture the desktop at its normal scale. Supply one wider hero image and tight workflow crops that preserve the surrounding app context. Preview each in the website layout at desktop and phone widths. Keep command output readable and check for personal paths, account details or connection strings before using the images.
4. Put final approved originals in the product documentation and copy the approved web versions to the site's assets directory. Verify each caption, alt text and public claim against the captured release. Record the release tag with the image credits.
