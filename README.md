# renovate-apko-reproduction

Public reproduction for the apko manager proposed in
[renovatebot/renovate#48404](https://github.com/renovatebot/renovate/pull/48404).

The goal is to run Renovate from the fork branch
([msasaki666/renovate@feat/apko-manager](https://github.com/msasaki666/renovate/tree/feat/apko-manager))
against real `apko.yaml` files and check that it updates both the package pins
and the `apko.lock.json` produced by `apko lock`.

Setup is still in progress.
