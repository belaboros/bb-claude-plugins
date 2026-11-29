# Sample prompt

The prompt that produced [sample-output.html](sample-output.html) and [sample-output.png](sample-output.png), written with [../prompt-template.md](../prompt-template.md). It deliberately asks for an app screen rather than a copy of the style's diagram sample, to show the style carried over to new components.

```text
/create-mock-ui

Style: dark-blue-webapp-UI
Output: mocks/incident-console-step-3.html
Canvas: 924 × 728

Screen: An on-call incident console for the fictional company Northwind Cloud,
        at the moment the rollback of a bad release starts.
Header: "Step 3", title "On-call engineer rolls back checkout-api",
        subtitle "Error rate on checkout-api jumped to 7.8% after release v2.14.0.
        Maya Chen confirms the rollback to v2.13.2; traffic drains from the bad pods first."

Layout: narrow left sidebar | main area (stats row on top, services table below) | right timeline panel

Components:
- sidebar: product name "Northwind Ops" with a small violet icon box;
  nav items Overview, Incidents (current), Deployments, Services, Runbooks;
  a section "On call" with Maya Chen (avatar MC, "Primary · EU shift")
- main, stats row: Error rate 7.8% (down, "+6.9 pts in 12 min"), p95 latency 1.42 s
  ("+880 ms"), Affected orders 312 ("since 14:02"), Rollback progress 40% with a bar
- main, table "Services" with columns Service, Version, Status, Error rate:
  checkout-api v2.14.0 → v2.13.2 ROLLING BACK (active row) 7.8%;
  payment-svc v5.3.1 DEGRADED (warn) 2.1%; cart-svc v3.9.0 HEALTHY 0.2%;
  inventory-svc v4.0.4 HEALTHY 0.1%; search-svc v1.22.0 HEALTHY 0.0%
- main, above the table: tabs Services (current), Alerts, Logs, and a "Rollback" primary button
  plus a ghost "Page team" button
- right panel, "Timeline": 14:02 deploy v2.14.0 (done), 14:09 alert fired "5xx > 5%" (error),
  14:11 Maya acknowledged (done), 14:14 rollback started — chip "▶ deploy.rollback checkout-api" (active),
  later: post-mortem (off)

Highlight: the checkout-api table row and the rollback timeline entry
Dimmed: the future post-mortem entry
Legend: none (app screen)

Content: fictional names only, no logos
```
