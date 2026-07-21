# Demo evidence

These files are synthetic and intentionally contain a coherent incident narrative:

- `synthetic_equipment_manual.md`: demo operating limits and inspection sequence.
- `operator_note.txt`: operator's observation before the stop.
- `maintenance_history.csv`: previous work orders.
- `sensor_motor_02.csv`: generated temperature, vibration, current, and RPM data.
- `alarm_panel.png`: synthetic panel screenshot for testing image upload.

For audio testing, record yourself reading `operator_note.txt`, save it as MP3/WAV, and upload it to the incident workspace. With `GEMINI_API_KEY` configured, the backend will transcribe and index it.
