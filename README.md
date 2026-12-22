# AI Ops Ticket Assistant

A portfolio demo showing how operational tickets can be triaged into category, priority, suggested next step and a clean shift-handover summary.

## Honest scope
This public version is a transparent rule-based prototype, not a production LLM system and not employer code. It demonstrates the workflow design behind AI-assisted operations tools: classify, prioritise, summarise and keep a human in control.

> Sample tickets only. No employer, customer or confidential data. Development was AI-assisted; I reviewed the logic, tested it and can explain the design and limitations.

## Features
- Keyword-based category detection: network, hardware, power, safety, access
- Priority scoring from impact words
- Suggested first checks per category
- Handover summary generation
- Unit tests

## Run
```bash
python3 assistant.py "Fibre link down on rack row, multiple hosts affected"
python3 -m unittest
```

## Skills shown
Python, workflow automation, incident triage, human-in-the-loop design, testing.
