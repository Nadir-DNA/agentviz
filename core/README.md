# AgentViz Refactored Core

## Architecture

```
core/
├── models/           # Dataclasses pures
│   ├── agent.py
│   ├── vector2.py
│   └── project.py
├── components/       # Logique métier
│   ├── movement.py
│   ├── gamification.py
│   └── task.py
├── systems/          # Systèmes globaux
│   ├── agent_manager.py
│   ├── office.py
│   └── telemetry.py
└── utils/            # Helpers
    └── constants.py
```

## Pattern
- Models: données pures, immutables
- Components: logique métier, stateful
- Systems: coordination, glue code
