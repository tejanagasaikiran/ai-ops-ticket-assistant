# AIRR Transfer Assistant

Demo prototype for a Bristol BriCS presentation scenario: a researcher must move 100,000 files totalling 500GB to an AI Research Resource such as Isambard-AI.

## Problem
Many small files cause per-file overhead. Wrong destination, quota, slow Wi-Fi/VPN, interruptions and checksum failures make users restart and raise vague tickets.

## What this demo does
- `preflight`: counts files/bytes, warns on small-file overhead, home-storage destination and quota.
- `pilot`: estimates transfer time from measured/assumed Mbps before committing.
- `transfer`: copies with a state file. Interrupt it, run again, completed files are skipped.
- `verify`: checks SHA256 checksums and reports copy-paste error codes.

## Error panel
- `TRF-QUOTA-001` destination quota too small
- `TRF-DEST-002` home storage used for dataset
- `TRF-NET-003` pilot speed slow
- `TRF-CHECKSUM-004` checksum mismatch
- `TRF-PERM-005` permission denied
- `TRF-RESUME-006` interrupted, resume available

## Try it
```bash
mkdir -p demo-src/sub && printf hello > demo-src/a.txt && printf world > demo-src/sub/b.txt
python3 transfer_assistant.py preflight demo-src /project/data
python3 transfer_assistant.py pilot demo-src --mbps 100
python3 transfer_assistant.py transfer demo-src demo-dst --state state.json --limit 1
python3 transfer_assistant.py transfer demo-src demo-dst --state state.json
python3 transfer_assistant.py verify demo-src demo-dst
```

## Honest scope
Prototype/learning demo. Not production Slurm/AIRR software. In production this pattern would sit in front of supported routes such as data-mover staging, rclone/AWS CLI, or resumable rsync, with Slurm for large internal copies.
