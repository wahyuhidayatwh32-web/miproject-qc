# miproject-qc

Small QC toolkit for [Mine-imator](https://www.mineimator.com/) project
files (`.miproject`), built for animators who edit project files
programmatically and need proof that an edit changed exactly what it
was supposed to change — nothing more.

## Why

A `.miproject` file is JSON, so it is tempting to generate or patch
keyframes with a script. Two traps make naive diffs misleading:

1. **Timeline order is not stable.** Re-saving in the editor can
   reorder the timeline array, so position-based comparisons report
   phantom changes. This tool matches timelines by identity
   (model part + parent chain), never by array position.
2. **Missing values are not zero.** The editor omits keyframe values
   equal to defaults, so "absent" and "0" must be reported as the
   different states they are.

## Usage

```bash
# Summarize a project: format, resolution/fps, timelines, keyframes
python3 miproject_qc.py summary scene.miproject

# Semantic diff between two projects
python3 miproject_qc.py diff before.miproject after.miproject

# CI-style guard: fail unless exactly one change was made
python3 miproject_qc.py diff before.miproject after.miproject --expect 1
```

## Tests

```bash
python3 -m pytest tests/
```

## Roadmap

- Validate keyframe ranges against a shot plan (frame count, fps).
- Check foot-plant stability across keyframes.
- Report bend/IK fields present in a project.
- Export a human-readable shot/QC report (Markdown).

## License

MIT — see [LICENSE](LICENSE).
