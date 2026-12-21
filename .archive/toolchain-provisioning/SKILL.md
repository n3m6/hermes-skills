---
name: toolchain-provisioning
description: "Use when installing pinned language runtimes on a box."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [toolchain, node, rust, install, setup, no-sudo]
    related_skills: [coding-agent-ops, private-repo-access]
---

# Toolchain provisioning

Install the exact runtimes a repo pins, on whatever machine you were handed, and
prove the install with the repo's own checks. The pin in the repo is the target;
"latest stable" is not.

## When to Use

- A fresh or re-imaged box needs the runtimes a checkout requires.
- `cargo`, `rustc`, `node` or `npm` is missing, or present at a version the pin
  rejects.
- You must install a specific runtime version without sudo and without moving
  system packages.
- A gate or test run reports a toolchain mismatch against CI.

## 1. Read the pin before installing anything

- `rust-toolchain.toml` — channel, components, profile. That file IS the version.
- CI workflows — the `node-version` / python in the workflow is the real pin even
  when prose is looser; when docs and CI disagree, follow CI and mention the drift.
- `package.json` `engines`, `.nvmrc`, `.node-version`, `.python-version`,
  `rust-version`, lockfiles.
- Do not install a version manager the repo does not use in order to satisfy a
  pin that already has an owner (rustup for Rust, the checked-in toolchain file).

## 2. Install per runtime

### Rust — let rustup resolve the pin

With `rustup` present, a `rust-toolchain.toml` is self-installing: run
`rustc --version` **inside the repo** and rustup downloads the channel and its
components. Verify every component, not just the compiler:

```bash
cd <repo> && rustc --version && cargo --version
cargo fmt --version && cargo clippy --version
rustup component list --installed --toolchain <channel>
```

No rustup and no pin: install user-level, then name the channel explicitly —
`curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y --profile minimal`
followed by `rustup toolchain install <channel> --component rustfmt,clippy`.

### Node — official tarball when sudo is unavailable

Check `sudo -n true` first. Without it, stay out of `/usr/local` and out of the
package manager: a distro's `nodejs` is pinned to the distro release and is
often years behind. Install under `~/.local/opt` and link into a directory
that is already ahead of any bundled runtime on PATH.

`scripts/install-node-tarball.sh <major> [lts]` does the whole job: resolve the
newest release of that major from `https://nodejs.org/dist/index.json`,
download the tarball, verify it against the vendor's `SHASUMS256.txt`, extract
to `~/.local/opt`, and symlink `node npm npx corepack` into `~/.local/bin`.

The rules it encodes:
- Verify the checksum before extracting; a truncated download otherwise surfaces
  later as a confusing ELF or segfault error.
- Take the newest patch of the pinned MAJOR, never the newest major — a major
  bump changes V8 and runtime behaviour the repo's tests may depend on (native
  TypeScript stripping is exactly this kind of surface).
- Symlink, do not copy, and leave any previous/bundled runtime in place:
  `which -a node` should list both with the pinned one first.

## 3. Prove it with the project's own check

A version banner proves the binary starts, not that the repo can use it. Run the
smallest target that exercises the pin:

- Node whose `.mjs` tests `import './x.ts'`: `node --test <test files>` — passing
  proves native type stripping works at this version.
- Rust: `cargo metadata --format-version 1 >/dev/null` parses the manifests
  without compiling; then the repo's fast test target, or its build door if it
  forbids direct cargo invocations.
- Report the versions AND the check that passed; "installed Node 24" alone is a
  claim, the test line is evidence.

## Pitfalls

- **`which node` may be a bundled runtime, not the system one.** Agents that ship
  their own tools keep node under a private prefix; check `which -a` and PATH
  order before concluding that node or npm is missing, or that a version
  mismatch is the repo's fault.
- **PATH order decides which install wins, and a new shell re-resolves it.**
  Put links in a directory that is already first on PATH; appending an export to
  a dotfile reaches only the shells that read that file. `hash -r` in the current
  shell after creating links.
- **`-F` vs `-f`:** API clients that shell out to `gh api` must use `-F` for
  booleans; `-f` sends the literal string and the API rejects it.
- **A home-directory install leaves no trace in `apt`/`dpkg`.** State the path
  and the version in the report so the next session does not install a second
  copy beside it.
- **Don't upgrade a system package to meet a newer pin.** The distro package set
  is shared with other software that was built against it; a side-by-side
  user-level install is the reversible move.
