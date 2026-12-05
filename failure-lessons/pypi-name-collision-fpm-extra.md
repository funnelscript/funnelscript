# Failure Lesson: Optional extra resolved to an unrelated PyPI project (FL-029)

## What happened
`[project.optional-dependencies] fpm = ["fpm>=0.1.0"]` named the bare PyPI project `fpm`. That name is owned by the Fortran Package Manager (fortran-lang), so `pip install funnelscript[fpm]` installed fpm 0.12.0, an unrelated tool. `uv.lock` had that package locked.

## Incorrect assumption
A dependency name that matches our repository name refers to our package. The FunnelScript `fpm` package is not published to PyPI under that name.

## Guard
`tests/test_packaging_extras.py` fails if any extra requires the canonical project name `fpm`. Restore an extra only after the package is published under an unambiguous distribution name (for example `funnelscript-fpm`) and this test is updated to name it.
