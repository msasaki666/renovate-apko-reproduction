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
