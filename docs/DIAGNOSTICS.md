# Diagnostic Codes

Every `funnelscript check` failure has one stable code. Text output shows it as `error[CODE]`; `--format json` puts it in the `code` field.

| Code | Meaning | Typical fix |
| :--- | :--- | :--- |
| FNL-E100 | Unclassified failure | Report it as a bug with the source that produced it. |
| FNL-E101 | Lexical error: a character or literal the lexer cannot read | Correct the character, close the string, or fix the number. |
| FNL-E102 | Syntax error, including missing modules and empty files | Follow the expected syntax named in the message. |
| FNL-E103 | Malformed JSON input | Fix the JSON at the marked character. |
| FNL-E104 | Legacy `.fnl` extension | Rename the file to `.fnls`. |
| FNL-E105 | File missing or unreadable | Check the path and permissions. |
| FNL-T201 | Type mismatch, including dimensional mismatch | Make operand and declared types agree; no implicit casts. |
| FNL-T202 | Schema validation failure (no source position) | Correct the named field. |
| FNL-T203 | Non-dimensionless argument to a transcendental function | Pass a dimensionless value. |
| FNL-T204 | Dimensional contract violation | Match the declared unit. |
| FNL-T205 | Trait conformance failure | Implement the Trait's fields and handlers with matching signatures. |
| FNL-T210 | Duplicate declaration, member, field, event or rule | Rename or remove one of the two. |
| FNL-T211 | Unknown name: state, field, event, function or type | Fix the spelling or declare it first. |
| FNL-T212 | Wrong number of arguments to a function or event | Pass exactly the declared arguments. |
| FNL-T213 | Division by a literal zero | Divide by a non-zero value or guard the rule. |
| FNL-T214 | Value outside its allowed range (non-finite, outside 64-bit `int`, probability outside [0, 1], negative delay) | Use a finite value inside the range. |
| FNL-T215 | Construct used where the language forbids it (sampling outside transitions, expression too deep) | Move or simplify the expression. |
| FNL-S301 | Strategy field value outside its range (a score or share outside [0, 1], a negative price, a budget or duration that is not positive, an audience size below 1) | Use a value inside the range the message names. |
| FNL-S302 | Strategy reference to an undefined entity, or to an entity of the wrong kind (a touchpoint where the trigger source must be an audience) | Use the name of a declared entity of the expected kind. |
| FNL-S303 | Strategy entity name declared twice (audiences and touchpoints share one namespace) | Give every audience and touchpoint a unique name. |
| FNL-W301-W304 | Strategy linter findings | See the hint printed with each finding. |
| FNL-O301-O305 | World composition checks (ownership, collisions between imported declarations) | See the hint printed with each finding. |

Warnings never change the exit code. Errors exit with `1`; file I/O problems exit with `2`.
