# renovate-apko-reproduction

This repository shows the apko manager from [renovatebot/renovate#48404](https://github.com/renovatebot/renovate/pull/48404) updating real Wolfi package pins and the `apko.lock.json` files next to them.

The code under test is [msasaki666/renovate](https://github.com/msasaki666/renovate) branch `feat/apko-manager`. The commit read while writing these files is [`ac3876c`](https://github.com/msasaki666/renovate/commit/ac3876caf4cf0a9a8cf617c28d93105828285176).

## Files

`apko.yaml` and `curl/apko.yaml` use the Wolfi repository `https://packages.wolfi.dev/os` and the signing key `https://packages.wolfi.dev/os/wolfi-signing.rsa.pub`. `archs` lists `x86_64` and `aarch64`. `apko lock` expects those apk architecture names.

`wolfi-baselayout` and `ca-certificates-bundle` have no version. `bash` is pinned to `5.2.37-r0`. `curl` is pinned to `8.12.1-r0`. Both pins are older than the newest build in the Wolfi index for each architecture.

Each `apko.lock.json` was written by `apko lock` from apko 1.5.3. The root lock records `bash` `5.2.37-r0` for `x86_64` and for `aarch64`. The curl lock records `curl` `8.12.1-r0` for both architectures.

## Run

`.github/workflows/renovate.yml` checks out the fork, installs it with pnpm, builds it, installs apko 1.5.3 onto `PATH`, and runs `node dist/renovate.js`. `binarySource` is `global`, so Renovate calls that `apko` binary. Onboarding is disabled. `requireConfig` is `required`, and Renovate reads `renovate.json`. The workflow authenticates with `GITHUB_TOKEN`.

Open the Actions tab and choose Run workflow. Set `renovate_ref` to test another branch or commit of the fork. The workflow also runs every Monday at 06:00 UTC.

`renovate.json` disables the `github-actions` manager. The workflow file is the runner for this repository, and the default token cannot change files under `.github/workflows`.

## Results

[This run](https://github.com/msasaki666/renovate-apko-reproduction/actions/runs/47022686358) finished successfully on 3 December 2026. It built fork commit `ac3876c` and called apko 1.5.3.

It opened two pull requests.

- [Update bash APK package to v5.3-r15](https://github.com/msasaki666/renovate-apko-reproduction/pull/1) changes `bash=5.2.37-r0` to `bash=5.3-r15` in `apko.yaml`. The lock records `bash` `5.3-r15` for `x86_64` and for `aarch64`.
- [Update curl APK package to v8.23.0-r5](https://github.com/msasaki666/renovate-apko-reproduction/pull/2) changes `curl=8.12.1-r0` to `curl=8.23.0-r5` in `curl/apko.yaml`. The lock records `curl` `8.23.0-r5` and `libcurl-openssl4` `8.23.0-r5` for both architectures. It drops `openssl-3.6-libcrypto` and `openssl-3.6-libssl` at `3.6.5-r7`, and adds `nghttp3` `1.19.0-r1` and `ngtcp2` `1.26.0-r1`, for both architectures.

An earlier build ran `apko lock apko.yaml` with the working directory set to `curl`, so `config.name` in the curl lock changed from `curl/apko.yaml` to `apko.yaml`. That was fixed in [`7f36b86`](https://github.com/msasaki666/renovate/commit/7f36b86444). After the fix, [this run](https://github.com/msasaki666/renovate-apko-reproduction/actions/runs/47033708978) rebuilt PR #2 from fork commit `ddea5b5`, and the curl lock keeps `config.name: curl/apko.yaml`.

## Scenarios

Each directory is a separate `apko.yaml`. `generate-locks` runs apko 1.5.3 and commits `apko.lock.json` where the command succeeds. `no-lock` is the exception. It has no lock file. The Actual column says what those runs showed.

| Scenario | What it covers | Expected result | Actual result |
| --- | --- | --- | --- |
| `apko.yaml`, `curl/apko.yaml` | Wolfi pins and an existing lock. Already exercised by the run above. | Pin and lock both move, for `x86_64` and `aarch64`. | Seen in PR 1 and PR 2. |
| `tagged` | `curl=8.12.1-r0@wolfi`, and the unversioned packages also use `@wolfi`. | The update keeps the `@wolfi` suffix. The lock records `curl` for both architectures. `config.name` stays `tagged/apko.yaml`. | [PR 2](https://github.com/msasaki666/renovate-apko-reproduction/pull/2) moved the pin to `curl=8.23.0-r5@wolfi` and the lock to `8.23.0-r5` on both architectures. `config.name` stayed `tagged/apko.yaml`. A later `apko lock` then failed with `ca-certificates-bundle` not in indexes, so the unversioned packages now carry `@wolfi` too. |
| `multi-repo` | Alpine v3.21 `main` and `community`, and every public key from Alpine 3.21 `alpine-keys`. `curl` is pinned to `8.14.1-r3`, the only `8.14.1` build the solver listed. | Renovate sees both repository URLs. A lock is produced. A newer curl, if one is published, moves the pin and the lock. | [PR 2](https://github.com/msasaki666/renovate-apko-reproduction/pull/2) changed the yaml from `8.14.1-r0` to `8.14.1-r3` and did not touch a lock, because `apko lock` rejected `8.14.1-r0`. The log fetched both `main` and `community` for `x86_64` and `aarch64`. |
| `alpine` | Alpine v3.21 `main`, with `alpine-baselayout`, `alpine-keys`, and `busybox=1.37.0-r15`. The solver listed no older pkgrel. | A lock is produced. Renovate opens a pin update only after a newer `busybox` is published. | [PR 3](https://github.com/msasaki666/renovate-apko-reproduction/pull/3) changed the yaml from `1.37.0-r0` to `1.37.0-r15`. The log says `No alpine/apko.lock.json found`. No lock was created. |
| `no-lock` | `git=2.47.1-r0` and no `apko.lock.json`. | Renovate updates the pin and does not create a lock. The log says `No no-lock/apko.lock.json found`. | [PR 4](https://github.com/msasaki666/renovate-apko-reproduction/pull/4) changes only `no-lock/apko.yaml`, from `git=2.47.1-r0` to `git=2.56.1-r3`. The log says `No no-lock/apko.lock.json found`. |
| `lockfile-maintenance` | `bash=5.2.37-r33`, with `wolfi-baselayout` and `ca-certificates-bundle` unversioned. `lockFileMaintenance` is enabled at the top level, schedule `at any time`. | A version-update PR bumps `bash` and rewrites the lock. A separate maintenance branch is created for every apko file that already has a lock, when `apko lock` changes that lock. | [PR 1](https://github.com/msasaki666/renovate-apko-reproduction/pull/1) bumps this file to `bash=5.3-r15` and rewrites its lock. [PR 6](https://github.com/msasaki666/renovate-apko-reproduction/pull/6) is the maintenance PR. Fresh locks were left unchanged. The only maintenance diff is `broken-lock/apko.lock.json`. |
| `min-age` | `bash=5.2.37-r0`, with unversioned `wolfi-baselayout` and `ca-certificates-bundle`. `minimumReleaseAge` is `30 days`, and the update is grouped as `min-age`. | The pin moves to the newest `bash` that is at least 30 days old. The lock still moves the unversioned packages to the newest versions. | [PR 5](https://github.com/msasaki666/renovate-apko-reproduction/pull/5) sets bash to `5.3-r14` on both architectures. `5.3-r15` is 9 days old (`2026-11-23`), so the 30 day rule skips it. The lock keeps `wolfi-baselayout` `20230201-r31` and `ca-certificates-bundle` `20261020-r1` on both architectures. |
| `nested/deep` | `bash=5.2.37-r30`, two directories down. | The pin moves to `5.3-r15` or newer for both architectures. `config.name` stays `nested/deep/apko.yaml`. | [PR 1](https://github.com/msasaki666/renovate-apko-reproduction/pull/1) does that. `config.name` stayed `nested/deep/apko.yaml`. |
| `broken-lock` | `bash=5.2.37-r0` plus an `apko.lock.json` that is not JSON. `generate-locks` does not rewrite it. | Extract still proposes the bash update. Lock file maintenance rewrites the lock into real JSON. | Extract logged `Failed to parse apko lock file` and continued. [PR 1](https://github.com/msasaki666/renovate-apko-reproduction/pull/1) updates the yaml to `bash=5.3-r15` and its lock. [PR 6](https://github.com/msasaki666/renovate-apko-reproduction/pull/6) rewrites the same lock from the old pin into valid JSON, `bash` `5.2.37-r0` on both architectures, `config.name` `broken-lock/apko.yaml`. |
| `multi-arch` | `archs` is `x86_64` and `aarch64`. `curl=8.12.1-r0`. | The update PR rewrites the lock for both architectures. | [PR 2](https://github.com/msasaki666/renovate-apko-reproduction/pull/2) updates `multi-arch/apko.yaml` and its lock. `curl` is `8.23.0-r5` for `x86_64` and `aarch64`. `config.name` stays `multi-arch/apko.yaml`. |
| `version-constraints` | `bash=5.2.37-r0`, `curl>=8.12.1`, `git~2.56`, and `jq<2`. `git~2.47` is not in the file. apk `~` is a token prefix, so `~2.47` matches neither indexed `2.39.0-r0` nor `2.56.1-r3`. | Record whether each spec is updated, left in place, or skipped. | [PR 1](https://github.com/msasaki666/renovate-apko-reproduction/pull/1) changes only `bash=5.2.37-r0` to `bash=5.3-r15`, and the lock's bash entries on both architectures. `curl>=8.12.1`, `git~2.56`, and `jq<2` stay put, with `updates: []`. Their locked versions are already inside the constraint (`8.23.0-r5`, `2.56.1-r3`, `1.8.2-r5`). No skipReason on those three. |
| `file-names` | `file-names/apko.yml` and `file-names/something.apko.yaml`. The pattern in `index.ts` at `b65b0e37` is `/(^|/)apko\.ya?ml$/`. | `apko.yml` is updated, including its lock. `something.apko.yaml` is left alone. | [PR 2](https://github.com/msasaki666/renovate-apko-reproduction/pull/2) updates `file-names/apko.yml` and `file-names/apko.lock.json`. `something.apko.yaml` is in no PR, and the run log never mentions it. |
| `rebase` | `bash=5.2.37-r30` and a real lock. | After the PR is open, an edit on `main` and the rebase checkbox regenerate the lock on the PR branch. | [PR 1](https://github.com/msasaki666/renovate-apko-reproduction/pull/1) was rebased in [run 47059968220](https://github.com/msasaki666/renovate-apko-reproduction/actions/runs/47059968220). The log says `PR rebase requested=true` on `renovate/bash-5.x` and runs `apko lock rebase/apko.yaml`, then lists `rebase/apko.lock.json` in the updated artifacts. Branch `6576b7f` sits on `42d8716`. `rebase/apko.yaml` keeps the main comment and `bash=5.3-r15`. The lock has `bash` `5.3-r15` for `x86_64` and `aarch64`, and `config.name` stays `rebase/apko.yaml`. |
| `url-keyring` | Keyring is `https://packages.wolfi.dev/os/wolfi-signing.rsa.pub`. `bash=5.2.37-r33`. | `apko lock` fetches that URL. The bash pin and the lock both move. | [PR 1](https://github.com/msasaki666/renovate-apko-reproduction/pull/1) updates `url-keyring/apko.yaml` to `bash=5.3-r15` and the lock for both architectures. `config.name` stays `url-keyring/apko.yaml`. The https keyring was enough for `apko lock` to succeed. |
| `no-archs` | Wolfi config with no `archs` list. A small valid lock is already committed so Renovate will try `apko lock`. | `apko lock` fails because apko requests all nine architectures and Wolfi `x86` 404s. The failure shows up in the generate-locks log and, on the update, as an artifact error. | [generate-locks 47059060942](https://github.com/msasaki666/renovate-apko-reproduction/actions/runs/47059060942) 404s on `https://packages.wolfi.dev/os/x86/APKINDEX.tar.gz`. [PR 1](https://github.com/msasaki666/renovate-apko-reproduction/pull/1) still updates the yaml to `bash=5.3-r15` and does not change the lock. The run log says `apko lock failed` for `no-archs/apko.yaml`, and both PR 1 and [PR 6](https://github.com/msasaki666/renovate-apko-reproduction/pull/6) have an "Artifact update problem" comment for `no-archs/apko.lock.json` with that 404. |

Skipped:

- Local repository tags. A `@local` path needs a directory of signed packages. The manager classifies that tag as `local-dependency` and does not propose an update, so a lock would not produce a pin change. Building that package directory is a separate project.
- `include`. Left for a later pass.

