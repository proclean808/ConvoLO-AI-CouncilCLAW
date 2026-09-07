# ConvoLO AI CouncilCLAW

Personal two-phone AI operating environment for one founder/operator.

This is not a public multi-tenant SaaS product. PlatFormula.One is a separate founder project and is not part of this build.

ConvoLO is the primary human interface. CouncilCLAW coordinates the AI services the owner already has. Make is the workflow fabric. Grok Bot, Grok Build, and Grok Voice are distinct. PhoneCLAW is the existing Android device-control path in `proclean808/PhoneCLAW`. Alpha and Beta are the two phones.

## POC

Jon speaks on Alpha. ConvoLO resolves the request. Make or the local stand-in runs a personal scenario. Grok Bot does one part. Beta acts through PhoneCLAW when required. Evidence comes back. ConvoLO tells Jon what actually happened. Repeat. Reboot one phone. Break a step on purpose and report the failure instead of pretending completion.

## Run

```bash
pip install -e ".[dev]"
pytest -q
convolo demo --utterance "Research two options, have Grok Bot draft the recommendation, put the draft on Beta"
convolo demo --utterance "Put the draft on Beta" --break-step beta.inject
```

Dry-run is the default. The runtime never invents a successful device action.
