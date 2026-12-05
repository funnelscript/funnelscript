# Failure Lesson: Executable name collision with an unrelated tool (FL-031)

## What happened
`funnelscript fpm` forwarded to whatever `fpm` was first on `PATH`. `fpm` is also the Fortran Package Manager, so the wrong tool could run. The package manager was renamed to `fnpm` (distribution and command).

## Guard
`fpm_command` tries `fnpm` first, then the deprecated `fpm`. `tests/test_cli_fnpm_discovery.py` pins the order. Remove the `fpm` fallback once the legacy alias is dropped, because the fallback can still select the Fortran binary.
