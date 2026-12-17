# Publishing the Axon SDKs

Update `version.bzl` on the commit you want to publish and push a matching Git tag to `MoFHeka/execution-ucx`. For example, use `v0.0.1` for `version = "0.0.1"`. The [publishing workflow](../.github/workflows/publish.yml) checks the tag against that commit before it starts either publishing job.

```sh
git tag "v$(python3 -c 'import runpy; print(runpy.run_path("version.bzl")["version"])')"
```

- **Bazel Central Registry**. Set the GitHub Actions variable `BCR_FORK` to the registry fork's `owner/repository` and the secret `BCR_PUBLISH_TOKEN` to a classic GitHub personal access token with the permissions required by [Publish to BCR](https://github.com/bazel-contrib/publish-to-bcr#setup). The workflow submits a registry PR using the GitHub-generated tag archive and requests the [BCR-documented exception for the archive URL stability check](https://github.com/bazelbuild/bazel-central-registry/blob/main/docs/README.md#validations). The archive checksum, builds in `.bcr/presubmit.yml`, and BCR approval are still required.
- **PyPI**. Configure an [Axon Trusted Publisher](https://docs.pypi.org/trusted-publishers/) for `axon-ucx`, repository `MoFHeka/execution-ucx`, workflow `publish.yml`, and environment `pypi`. The workflow builds and checks the Linux x86-64 wheels for CPython 3.12 and 3.14 with the CPU toolchain before uploading them.
