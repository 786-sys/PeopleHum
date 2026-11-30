# Demo recording checklist

## Before recording

1. Use the hybrid parser build. Do not run the optional full hybrid model evaluation if you are proceeding with the recorded pure-Qwen baseline and clearly state that the hybrid version has not had a full live-model replay.
2. From a second CMD window, run `test.bat`; the packaged hybrid suite is expected to report 63 tests passed. This is a short automated regression suite, not the long model evaluation.
3. Ensure Ollama is running and `qwen3:1.7b` is installed.
4. Set `.env` to `MOCK_LLM=0`, `LLM_MODEL=qwen3:1.7b`, and `LLM_TIMEOUT_SECONDS=240`. Do not show or record secrets.
5. Start with `run.bat` and open `http://localhost:8000` in Chrome or Firefox.
6. Close unrelated windows and notifications. Use 1280 x 720 or wider; keep browser zoom at 100%.
7. Make a 10-second audio test and confirm microphone capture.

## Game sequence

Start a fresh session and enter these commands in order:

1. `look around`
2. `take the rope and go east`
3. `go north` — this should be rejected from the Map Gallery because there is no north exit.
4. `go south` — enter the Keeper's Kiosk.
5. `talk to Ivo what do you sell?`
6. `buy the iron key`
7. Open the Debug panel and show parsed actions, validation outcomes and timing.

If the live application behaves differently, show the actual result. Do not fabricate a success or edit the state to match the script.

## Windows recording options

- **Xbox Game Bar:** press `Win + G`, open Capture, enable microphone capture, then press `Win + Alt + R` to start/stop recording.
- **OBS Studio:** add Display Capture or Window Capture and an Audio Input Capture source. Confirm the audio meter moves before recording. OBS is preferable for switching between the browser and README/terminal.

## After recording

- Keep the video at or below three minutes.
- Watch the exported file once and verify audio, readability and the sequence.
- Upload as an unlisted YouTube video or Google Drive file with "Anyone with the link" viewer access.
- Open the link in a private/incognito window before adding it to README.
