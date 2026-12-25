# Releasing Mp3TrackBuilder

## Release process

The official release is centralized in
`.github/workflows/windows-installer.yml`. It is the only workflow that
creates or updates a GitHub Release and attaches the Python distributions and
the Windows installer.

The `.github/workflows/package.yml` workflow remains a package build check for
pull requests and manual runs. It does not run on version tags and does not
publish releases.

## Prepare a version

1. Update the version in `pyproject.toml` on a dedicated branch.
2. Update explicit version references in the documentation when needed.
3. Open a pull request targeting `main`, then merge it after validation.
4. Create and push a `vMAJOR.MINOR.PATCH` tag from the validated commit on
   `main`, for example `v0.2.0`.

Tag creation remains manual. No workflow automatically changes the project
version, creates a tag, commits changes, or pushes to the repository.

## Automated publication

The version tag triggers the Windows Installer workflow. It verifies that the
tag matches `pyproject.toml`, builds and validates the Python wheel and source
distribution, builds the standalone Windows executable, and compiles the
Inno Setup installer.

After successful construction, a separate job creates or updates one GitHub
Release and attaches all release files:

- `Mp3TrackBuilder-installer.exe`
- Python wheel (`.whl`)
- Python source distribution (`.tar.gz`)

Pushes to `main`, pull requests, and manual workflow runs build artifacts but
do not publish a GitHub Release.

## PyPI

PyPI publication remains intentionally disabled. Mp3TrackBuilder is distributed
through GitHub Release assets.
