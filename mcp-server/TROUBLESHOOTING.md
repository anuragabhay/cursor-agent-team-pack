# MCP Server Troubleshooting Guide

## Quick Diagnosis

Run the test script to identify issues:

```bash
cd cursor-agent-team-pack/mcp-server
source venv/bin/activate
PYTHONPATH=../.. python test_server.py
```

## Common Issues

### Issue 1: "Error: MCP SDK not installed"

**Symptoms:**
- Server exits immediately
- Error message: "Error: MCP SDK not installed"

**Solution:**
```bash
cd cursor-agent-team-pack/mcp-server
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**Verify:**
```bash
source venv/bin/activate
python -c "from mcp.server import Server; print('OK')"
```

### Issue 2: "ModuleNotFoundError: No module named 'yaml'"

**Symptoms:**
- Import error when loading tools
- Error in Cursor MCP output

**Solution:**
```bash
cd cursor-agent-team-pack/mcp-server
source venv/bin/activate
pip install PyYAML
```

**Verify:**
```bash
source venv/bin/activate
python -c "import yaml; print('OK')"
```

### Issue 3: "ModuleNotFoundError: No module named 'parser'"

**Symptoms:**
- Import error for automation system modules
- Tools can't import parser, router, etc.

**Solution:**
1. Verify PYTHONPATH in `.cursor/mcp.json`:
   ```json
   "env": {
     "PYTHONPATH": "<PACK_ROOT>:<PACK_ROOT>/lib"
   }
   ```

2. Verify pack structure (parser and router are in lib/):
   ```bash
   ls cursor-agent-team-pack/lib/parser.py
   ls cursor-agent-team-pack/lib/router.py
   ```

### Issue 4: Cursor Shows "Error" Status

**Symptoms:**
- MCP server shows "Error" in Cursor Settings
- Tools not available in agent chat

**Diagnosis Steps:**

1. **Check Cursor Output:**
   - Cursor Settings → Tools & MCP → agent-automation → "Show Output"
   - Look for error messages

2. **Test Server Manually:**
   ```bash
   cd cursor-agent-team-pack/mcp-server
   source venv/bin/activate
   PYTHONPATH=<PACK_ROOT>:<PACK_ROOT>/lib python test_server.py
   ```

3. **Verify Configuration:**
   ```bash
   cat .cursor/mcp.json
   ```
   
   Should show (with `$(WORKSPACE_ROOT)` replaced by your actual workspace root):
   ```json
   {
     "mcpServers": {
       "agent-automation": {
         "command": "<PACK_ROOT>/mcp-server/venv/bin/python",
         "args": ["<PACK_ROOT>/mcp-server/server.py"],
         "env": {
           "PYTHONPATH": "<PACK_ROOT>:<PACK_ROOT>/lib"
         }
       }
     }
   }
   ```
   Replace `<PACK_ROOT>` with the absolute path to cursor-agent-team-pack.

4. **Check Virtual Environment:**
   ```bash
   ls -la cursor-agent-team-pack/mcp-server/venv/bin/python
   ```
   
   Should exist and be executable.

### Issue 5: Tools Return Errors

**Symptoms:**
- MCP server connects but tools fail
- Error messages in tool responses

**Diagnosis:**

1. **Test Tool Directly:**
   ```bash
   cd cursor-agent-team-pack/mcp-server
   source venv/bin/activate
   PYTHONPATH=<PACK_ROOT>:<PACK_ROOT>/lib python -c "from tools.task_checker import check_my_pending_tasks; print(check_my_pending_tasks('Lead Engineer'))"
   ```

2. **Check Config File:**
   ```bash
   ls cursor-agent-team-pack/config/config.yaml
   ```

3. **Check Workspace File:**
   ```bash
   ls PROJECT_WORKSPACE.md
   ```

## Verification Checklist

- [ ] Virtual environment created: `ls mcp-server/venv/bin/python`
- [ ] Dependencies installed: `source venv/bin/activate && pip list | grep mcp`
- [ ] Test script passes: `python test_server.py`
- [ ] Cursor config correct: `cat .cursor/mcp.json`
- [ ] PYTHONPATH set in config
- [ ] Cursor restarted completely
- [ ] Check Cursor Settings → Tools & MCP for status

## Getting Help

If issues persist:

1. **Collect Information:**
   - Cursor MCP output (Settings → Tools & MCP → Show Output)
   - Test script output
   - Python version: `python --version`
   - Virtual environment path

2. **Check Logs:**
   - Cursor logs (if available)
   - Test script output
   - Manual tool execution output

3. **Fallback:**
   - Use prompt files manually: `cursor-agent-team-pack/prompts/`
   - Automation system still works without MCP

## Test Commands

**Full test sequence:**
```bash
cd cursor-agent-team-pack/mcp-server
source venv/bin/activate
PYTHONPATH=../.. python test_server.py
```

**Individual component tests:**
```bash
# Test MCP SDK
source venv/bin/activate
python -c "from mcp.server import Server; print('MCP OK')"

# Test tool imports
PYTHONPATH=<PACK_ROOT>:<PACK_ROOT>/lib python -c "from tools.task_checker import check_my_pending_tasks; print('Tools OK')"

# Test tool execution
PYTHONPATH=<PACK_ROOT>:<PACK_ROOT>/lib python -c "from tools.task_checker import check_my_pending_tasks; result = check_my_pending_tasks('Lead Engineer'); print(f'Execution OK: {result.get(\"task_count\", 0)} tasks')"
```
