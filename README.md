# starling-community

Grok and Antigravity plugin for the public Starling Lite MCP.

**Endpoint:** <https://mcp.warbleoss.org/mcp> (`mode: readonly`)

The GitHub org `starling-ops` does not exist on this account. This repo is `warbletech/starling-community` until that org is created. The plugin name stays `starling-community`.

## Install

```bash
grok plugin install warbletech/starling-community --trust
```

Antigravity: add an MCP server with streamable HTTP URL `https://mcp.warbleoss.org/mcp`.

## What the model can call

Confirm with `tools/list`. As of the public demo:

- Scans and dry-run proposals: `scan_manifest`, `scan_helm`, `scan_model`, `propose_remediation`, `propose_remediation_llm`, `sandbox_project`
- Cluster reads (`list_namespaces`, `list_pods`, `get_pod`, `get_pod_logs`, `list_nodes`, `list_events`, `list_deployments`, `list_hpas`, `list_pod_metrics`, `list_node_metrics`, `list_services`, `get_configmap`, `cluster_summary`) appear only when `/health` reports `cluster: true`. No cluster is attached on the public demo today.

`scale_deployment`, `delete_pod`, and `apply_remediation` are not on this host.

## Smoke check

`python3 scripts/smoke-public-tools.py` calls `/health` and `tools/list` (stdlib only, no credentials). It fails if `mode` is not `readonly`, if `scale_deployment`, `delete_pod`, or `apply_remediation` is listed, or if `SKILL.md` lists a tool that `tools/list` does not confirm. The `smoke` workflow runs it on pull requests, on pushes to `main`, daily, and on demand.

Milestones: [MILESTONES.md](MILESTONES.md).

## License

Apache-2.0. See [LICENSE](LICENSE).
