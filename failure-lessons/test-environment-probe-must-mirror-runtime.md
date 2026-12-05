# Failure Lesson: Test availability probe did not mirror runtime discovery (FL-030)

## What happened
`tests/test_cli_fpm.py::_is_fpm_available` returned True when a sibling `fpm/src` directory existed. `funnelscript.cli.fpm_command` only uses that directory if `import fpm.cli` succeeds, which needs fpm's own dependencies (click, tomli-w). In a multi-repo checkout without those packages, the probe said "available", the CLI said "not found", and two tests failed (`test_cli_fpm_command_help`, `test_cli_fpm_command_init_scaffold`). In a single-repo checkout (for example a fresh Codespace) both passed.

## Incorrect assumption
A directory that looks like the tool is the tool.

## Guard
The probe now mirrors the runtime: PATH executable, an executable in a sibling `.venv`, or a sibling `src` that imports. It restores `sys.path` and `sys.modules` afterwards. Any new discovery step in `fpm_command` must be mirrored in the probe.
