# Project Workspace

**Purpose**: Shared workspace for agent collaboration. Sections may be trimmed to limits in `workspace_config.yaml` (e.g. max_recent_steps, max_plan_items, max_next_actions).

**Document Version**: 1.0  
**Last Updated**: (placeholder)

---

## 📊 Project Status Dashboard

**Overall Status**: (e.g. 🟡 In Progress)  
**Current Phase**: (placeholder)  
**Last Updated**: (placeholder)  
**Active Agents**: (placeholder)  
**Pending Approvals**: 0  
**Blockers**: None  
**Next Actions**: (placeholder)  
**User Intervention Required**: No  
**User setup required**: (Yes/No — populated when plan has API keys, secrets, env vars, etc.)

---

## 📋 Current Plan

(Placeholder: link or short description of current implementation plan / phase.)

### Before first test

(Checklist when external deps exist: API key in .env, env file created, activation delay noted, etc.)

- [ ] API key / secret added to `.env` (or configured location)
- [ ] `.env` created from `.env.example` (if applicable)
- [ ] Activation delay noted (e.g. new API keys take 1–2 hours)
- [ ] Server restarted after config changes (if applicable)

### external_dependencies

(Placeholder block for Orchestrator to parse. Planner outputs in standard format:)

```yaml
external_dependencies:
  - type: api_key
    name: VAR_NAME
    where: .env
    user_steps: "1. Sign up at URL\n2. Copy key to .env"
    activation_delay: "1-2 hours for new keys"  # optional
```

---

## ▶️ Next Actions

(Placeholder: next concrete task or "Orchestrator: next cycle.")

---

## 📝 Recent Steps

(Optional: last few work log lines or handoff notes; trim to max_recent_steps.)

---

## ✅ Approval Requests & Responses

(Optional: leave empty or add approval blocks when needed.)

---

## ⚠️ Blockers & Issues

(Optional: *No active blockers* or list.)

---

## 📝 Work Log (Latest First)

(Optional: work log entries in format `### [timestamp] [role] [task] [status]`.)
