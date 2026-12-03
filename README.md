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