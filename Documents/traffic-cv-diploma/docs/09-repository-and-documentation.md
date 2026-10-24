# 9. Repository and documentation

The technical sections are kept as Markdown in the GitLab repository, so every change is reviewed through a merge request.

```
traffic-cv-diploma/
  README.md
  docs/            one Markdown file per section of this plan
    diagrams/      Mermaid sources: context, use case, components, sequence
  src/             cv_worker, logic_engine, dashboard
  config/          zones and phase examples (placeholders)
  sim/             SUMO configuration and scenarios
  experiments/     evaluation scripts and result tables
  tests/
  .gitlab-ci.yml   lint and tests on every merge request
```

Working rules: `main` is protected; work happens in `feature/<topic>` branches; each merge request links its issue, passes the CI checks and is reviewed by a teammate; commit messages use a short prefix (`docs:`, `feat:`, `fix:`, `test:`); raw footage with identifiable people is never committed (NFR-4).
