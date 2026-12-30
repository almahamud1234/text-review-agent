# Project-Based DevOps Workflow & Interview Q&A Guide

Based on real projects: `devops-lab`, `FRA-UAS-2B-2-AI-Network-Monitoring` (`mobcom-project`), and `text-review-agent` (`toolkit/` + `slide-script-agent/`).

---

## 1. Project Portfolio Overview

| Project / Repo | Core Focus | Key Technologies |
|---|---|---|
| `almahamud1234/devops-lab` | End-to-End DevOps, IaC, DevSecOps & AI SRE | Ubuntu, Docker, Nginx, UFW, Terraform (multi-env), Ansible hardening, K3s/Kubernetes, GitHub Actions CI, Supply-chain/secrets, AI SRE agent |
| `FRA-UAS-2B-2-AI-Network-Monitoring` | 5G AI Network Monitoring & Auto-Diagnosis | Open5GS containers, Wireshark, passive/active telemetry, ML anomaly detection, Prometheus, Grafana, Alertmanager webhook, LLM tool-calling agent |
| `almahamud1234/text-review-agent` | Local-first Python CLI & Automation | Python, `pypdf`, TF-IDF similarity, 13-language detection & German B1 checks, log secret redaction (`sanitize`), CV matcher (`cv`), slide/script generator, `unittest` |

---

## 2. Project-Based Interview Q&A

### A. devops-lab (IaC, Kubernetes, Security & CI/CD)

**Q1: Why use both Terraform (`02-terraform-multi-env-infra`) and Ansible (`03-ansible-server-hardening`)?**
- Terraform provisions infrastructure and tracks state across environments (`dev`/`prod`).
- Ansible configures the provisioned servers (packages, UFW firewall, SSH hardening) idempotently.

**Q2: How do Docker, Nginx, and K3s (`01-production-web-platform`, `06-kubernetes-k3s-production-app`) fit together?**
- For single-node setups, Docker + Nginx reverse proxy + UFW keeps the stack simple and secure.
- For scaling and self-healing, K3s (lightweight Kubernetes) manages deployments, services, and health checks declaratively.

**Q3: How do you handle security in CI/CD (`12-devsecops-secrets-supply-chain`)?**
- Prevent hardcoded secrets with secret checks and `.gitignore`.
- Run automated validation (`verify.sh` and tests) inside GitHub Actions CI before merging.

**Q4: What is the main risk of an AI SRE agent (`14-autonomous-sre-remediation-agent`)?**
- Unintended remediation (restarting or deleting healthy services). Mitigation: scoped tools, auditable logs, and human-in-the-loop guardrails.

### B. FRA-UAS-2B-2-AI-Network-Monitoring (mobcom-project)

**Q5: Explain the end-to-end 5G monitoring flow.**
1. Collect passive/active telemetry from Open5GS containers and Wireshark captures.
2. Detect anomalies using unsupervised ML.
3. Visualize in Prometheus/Grafana and trigger alerts via Alertmanager webhook.
4. Run an LLM tool-calling diagnosis agent to summarize the root cause.

**Q6: Why add ML anomaly detection instead of only static thresholds?**
- Static thresholds miss subtle drifts or cause false positives; unsupervised ML flags deviations from normal traffic patterns.

### C. text-review-agent, toolkit/ & slide-script-agent/

**Q7: Why build this as a local-first Python CLI instead of calling cloud APIs?**
- Privacy and reliability: sensitive logs (`sanitize`), CVs (`cv`), and personal notes never leave the local machine.

**Q8: How are testing and documentation structured?**
- Separate `unittest` suites across `tests/`, `toolkit/tests/`, and `slide-script-agent/tests/`.
- Dual-audience `README.md` covering both plain-language overview/limitations and technical architecture/commands.

---

## 3. German B1 Interview Sentences

- "In meinem DevOps-Lab habe ich Terraform für die Infrastruktur und Ansible für die sichere Konfiguration kombiniert."
- "Im 5G-Projekt nutzen wir Prometheus, Grafana und ein Alertmanager-Webhook, um Fehler automatisch zu erkennen."
- "Mein Python-Tool läuft lokal, damit keine privaten Logs oder Dokumente ins Internet hochgeladen werden."
